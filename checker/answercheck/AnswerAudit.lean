/-
Copyright: MIT, see LICENSE.

The answer audit: decides whether a submitted `answer` is an explicit formula.

Problems that ask Erdős's "find the formula" questions are stated here as `Target answer`, where the
submitter supplies `answer` (a definition in their `Answer.lean`). Without a rule on `answer`, such a
target is closed by `answer := <the left-hand side>`. This audit is that rule. It is trusted code
(default branch only) and runs on the elaborated, kernel-checked definition, inside the sandbox.

It is a grammar check, not a list of banned names:

1. The answer file's own definitions are unfolded and the result is β- and ζ-reduced, so aliases,
   helpers and `let` disappear. What is left must be a formula in the variables of `answer`'s type:
   * a variable, or a numeric literal;
   * an application of an allowlisted operation (`free`, `typed` or `closed_only` in
     `checker/answer_allowlist.json`). It must be **fully applied**; its type arguments must be base
     types (ℕ, ℤ, ℚ, ℝ, plus the problem's extras, e.g. `Ordinal`, `ℝ × ℝ`); its instance arguments
     must be exactly the instances Lean synthesises for them; its proof arguments are ignored
     (proofs carry no data); its other arguments are formulas again;
   * `closed_only` operations (sums, floor, remainder, factorial, …), and `typed` operations at
     types outside their list, only in a subterm that does not mention the variables;
   * comparisons (`=`, `<`, `≤`, …) only at scalar types (ℕ, ℤ, ℚ, ℝ and the problem's extras).
2. A `fun` is allowed only as the answer's own parameters, as the body of a constant sum or product
   (`binder_ops`), or, where the problem allows it, as a set-builder at the very top of the answer.
   `∀`, `→`, `let`, projections and anything else are refused.

So no quantifier can be written (no binders), there is no iteration over the variables (sums only
over constants, no recursion, no function-typed values), no choice or search (not on the list), and
no instance can smuggle a definition in (instances must be the canonical ones, and the answer file
may not declare instances: checker/lint.py). The answer must also have exactly the type the target
expects, so that no coercion can be inserted.

Output: one line `ANSWER-AUDIT <json>` with `ok`, `findings` and `constants`.
-/
import Lean

open Lean Meta

namespace AnswerAudit

structure Config where
  free : Std.HashSet Name := {}
  closedOnly : Std.HashSet Name := {}
  typed : Std.HashMap Name (Array Name) := {}
  forbidden : Std.HashMap Name String := {}
  forbiddenPrefixes : Array (Name × String) := #[]
  /-- Types that may be type arguments (and the answer's parameter types). `Prod` and `Set` here
  allow `A × B` and `Set A` over base types `A`, `B`. -/
  baseTypes : Std.HashSet Name := {}
  /-- Types at which comparisons are allowed. -/
  scalarTypes : Std.HashSet Name := {}
  comparisons : Std.HashSet Name := {}
  /-- Operations whose function argument may be a `fun` (its index is not a variable). -/
  binderOps : Std.HashSet Name := {}
  /-- Set-builder constants allowed at the very top of the answer (empty: none). -/
  setBuilders : Std.HashSet Name := {}

structure St where
  findings : Array String := #[]
  used : Std.HashSet Name := {}

abbrev M := ReaderT (Config × Option ModuleIdx) (StateRefT St MetaM)

def finding (s : String) : M Unit :=
  modify fun st => if st.findings.contains s then st else { st with findings := st.findings.push s }

def getCfg : M Config := return (← read).1

def forbiddenReason (c : Name) : M (Option String) := do
  let cfg ← getCfg
  if let some r := cfg.forbidden[c]? then return some r
  for (p, r) in cfg.forbiddenPrefixes do
    -- string prefix, so `Erdos` covers `Erdos142.r`
    if p.toString.isPrefixOf c.toString then return some r
  match c with
  | .str _ s =>
    if s == "rec" || s == "recOn" || s == "brecOn" || s == "binductionOn" || s == "casesOn" then
      return some "recursion and pattern matching are not allowed in an answer"
    return none
  | _ => return none

partial def isBaseType (t : Expr) : M Bool := do
  let cfg ← getCfg
  let t ← whnfR (← instantiateMVars t)
  match t.getAppFn.consumeMData, t.getAppArgs with
  | .const n _, #[] => return cfg.baseTypes.contains n
  | .const ``Prod _, #[a, b] => return cfg.baseTypes.contains ``Prod && (← isBaseType a) && (← isBaseType b)
  | .const n _, #[a] => return n == `Set && cfg.baseTypes.contains `Set && (← isBaseType a)
  | _, _ => return false

def isScalarType (t : Expr) : M Bool := do
  match (← whnfR (← instantiateMVars t)).consumeMData with
  | .const n _ => return (← getCfg).scalarTypes.contains n
  | _ => return false

def mentionsVar (vars : Std.HashSet FVarId) (e : Expr) : Bool :=
  (e.find? fun x => match x with | .fvar f => vars.contains f | _ => false).isSome

/-- Unfold the submission's own definitions (not theorems), β- and ζ-reducing, until none is left. -/
def unfoldOwn (e : Expr) : M Expr := do
  let some own := (← read).2 | return e
  let mut e := e
  for _ in [0:200] do
    let env ← getEnv
    let isOwn (c : Name) : Bool := env.getModuleIdxFor? c == some own &&
      (match env.find? c with | some (.defnInfo _) => true | _ => false)
    unless (e.find? fun x => match x with | .const c _ => isOwn c | _ => false).isSome do
      return ← zetaReduce (← Core.betaReduce e)
    e := e.replace fun x => match x with
      | .const c ls => if isOwn c then (env.find? c).map (·.instantiateValueLevelParams! ls) else none
      | _ => none
    e ← zetaReduce (← Core.betaReduce e)
  finding "the answer's definitions nest too deeply to audit"
  return e

/-- A base that is `≥ 0` by construction, and not the literal `0`. A real power `b ^ t` with
`b < 0` is `exp (log |b| * t) * cos (π t)` (`Real.rpow`), and `(-1) ^ n` at ℝ is the parity of
`n`, so a power whose exponent depends on the variables would smuggle `cos`, parity and
integrality tests onto them. With `b ≥ 0` the power is `exp (log b * t)`, or `0 ^ t` where `b = 0`,
and none of these oscillate. A literal `0` base is refused outright (`0 ^ t` is the indicator of
`t = 0`). Accepted: positive numerals, `π`, `exp`, `sqrt`, `|·|`, casts from ℕ, `log` of a cast
from ℕ (`log n ≥ 0` for every natural `n`), and sums, products, quotients and powers of these. -/
partial def nonnegBase (e : Expr) : Bool :=
  let e := e.consumeMData
  let lit (n : Expr) : Option Nat := match n.consumeMData with | .lit (.natVal k) => some k | _ => none
  match e.getAppFn.consumeMData, e.getAppArgs with
  | .const ``OfNat.ofNat _, #[_, n, _] => (lit n).any (· > 0)
  | .const ``OfScientific.ofScientific _, #[_, _, m, _, _] => (lit m).any (· > 0)
  | .const `Real.pi _, #[] => true
  | .const `Real.exp _, #[_] => true
  | .const `Real.sqrt _, #[_] => true
  | .const `abs _, #[_, _, _, _] => true
  | .const ``Nat.cast _, #[_, _, _] => true
  | .const `Real.log _, #[a] =>
    match a.consumeMData.getAppFn.consumeMData with
    | .const ``Nat.cast _ => true
    | _ => false
  | .const ``HAdd.hAdd _, #[_, _, _, _, a, b] => nonnegBase a && nonnegBase b
  | .const ``HMul.hMul _, #[_, _, _, _, a, b] => nonnegBase a && nonnegBase b
  | .const ``HDiv.hDiv _, #[_, _, _, _, a, b] => nonnegBase a && nonnegBase b
  | .const ``HPow.hPow _, #[_, _, _, _, a, _] => nonnegBase a
  | _, _ => false

mutual

/-- Walk a formula. `vars`: the answer's variables (fvars). -/
partial def walk (e : Expr) (vars : Std.HashSet FVarId) : M Unit := do
  match e with
  | .mdata _ b => walk b vars
  | .fvar _ | .lit _ => return
  | .lam .. => finding "`fun` is only allowed as the answer's own parameters, the body of a constant sum or product, or (where the problem allows it) a set-builder at the top"
  | .forallE .. => finding "quantifiers and implications (∀, →) are not allowed in an answer"
  | .letE .. => finding "`let` is not allowed in an answer"
  | .proj .. => finding "structure projections are not allowed in an answer"
  | .sort _ => finding "a type is not allowed where a value is expected"
  | .bvar _ | .mvar _ => finding "internal: unexpected loose variable or metavariable"
  | .const .. | .app .. => walkApp e vars

partial def walkApp (e : Expr) (vars : Std.HashSet FVarId) : M Unit := do
  let cfg ← getCfg
  let f := e.getAppFn.consumeMData
  let args := e.getAppArgs
  let .const c _ := f
    | finding "only applications of allowlisted operations are allowed in an answer"; return
  if let some r ← forbiddenReason c then
    finding s!"`{c}` is not allowed: {r}"; return
  if ((← getEnv).find? c).isNone then
    finding s!"unknown constant `{c}`"; return
  unless cfg.free.contains c || cfg.closedOnly.contains c || (cfg.typed[c]?).isSome do
    finding s!"`{c}` is not on the answer allowlist (checker/answer_allowlist.json)"; return
  modify fun st => { st with used := st.used.insert c }
  -- the first type argument decides whether a typed operation is free
  let firstType := (args[0]?).bind (·.consumeMData.constName?)
  let tys := cfg.typed[c]?.getD #[]
  let closedHere := cfg.closedOnly.contains c ||
    ((cfg.typed[c]?).isSome && !(firstType.any fun t => tys.contains t))
  if closedHere && mentionsVar vars e then
    finding s!"`{c}` may only be used on constants, not on the answer's variables"
  -- a power whose exponent depends on the variables needs a base that is ≥ 0 by construction
  let power : Option (Expr × Expr) :=
    if c == ``HPow.hPow && args.size == 6 && firstType.any (· ∈ [`Real, `Rat, ``Int]) then
      some (args[4]!, args[5]!)
    else if c == `Real.rpow && args.size == 2 then some (args[0]!, args[1]!)
    else none
  if let some (b, x) := power then
    if mentionsVar vars x && !nonnegBase b then
      finding "a power whose exponent depends on the answer's variables needs a base that is ≥ 0 by construction (a positive numeral, π, exp, sqrt, |·|, a cast from ℕ, log of a cast from ℕ, or sums, products and quotients of these); a negative base gives cos and parity of the exponent. Write b ^ t as Real.exp (t * Real.log b)"
  if cfg.comparisons.contains c then
    match args[0]? with
    | some t =>
      unless ← isScalarType t do
        finding s!"`{c}` may only compare numbers (ℕ, ℤ, ℚ, ℝ or the problem's scalar types)"
    | none => pure ()
  let mut fType ← inferType f
  for a in args do
    let fType' ← whnf fType
    let .forallE _ bt body bi := fType'
      | finding s!"internal: `{c}` is applied to too many arguments"; return
    if ← isProp bt then
      pure () -- a proof: carries no data
    else
      match (← whnf bt) with
      | .sort u =>
        if u.isZero then walk a vars -- a proposition
        else unless ← isBaseType a do
          finding s!"`{c}` may only be used at base types (ℕ, ℤ, ℚ, ℝ or the problem's extras), not at `{← ppExpr a}`"
      | _ =>
        if bi.isInstImplicit then
          match ← synthInstance? bt with
          | some s =>
            unless ← isDefEq a s do
              finding s!"`{c}` must use the standard instance, not `{← ppExpr a}`"
          | none => finding s!"`{c}`: no standard instance for `{← ppExpr bt}`"
        else
          match a.consumeMData with
          | .lam n ty b _ =>
            if cfg.binderOps.contains c then
              unless ← isBaseType ty do
                finding s!"the index of `{c}` must range over a base type"
              withLocalDeclD n ty fun x => walk (b.instantiate1 x) vars
            else walk a vars
          | _ => walk a vars
    fType := body.instantiate1 a
  if (← whnfR fType).isForall then
    finding s!"`{c}` must be fully applied (no partial application)"

end

def parseConfig (j : Json) (extraBase extraScalar setBuilders : Array Name) : Except String Config := do
  let names (k : String) : Except String (Array Name) := do
    let a ← (j.getObjValD k).getArr?
    a.mapM fun x => do return (← x.getStr?).toName
  let free ← names "free"
  let closed ← names "closed_only"
  let typedObj ← (j.getObjValD "typed").getObj?
  let mut typed : Std.HashMap Name (Array Name) := {}
  for ⟨k, v⟩ in typedObj.toArray do
    let tys ← v.getArr?
    typed := typed.insert k.toName (← tys.mapM fun x => do return (← x.getStr?).toName)
  let forb ← (j.getObjValD "forbidden").getObj?
  let mut forbidden : Std.HashMap Name String := {}
  for ⟨k, v⟩ in forb.toArray do
    forbidden := forbidden.insert k.toName (← v.getStr?)
  let fp ← (j.getObjValD "forbidden_prefixes").getObj?
  let prefixes ← fp.toArray.mapM fun ⟨k, v⟩ => do return (k.toName, ← v.getStr?)
  let base ← names "base_types"
  let scalar ← names "scalar_types"
  let comparisons ← names "comparisons"
  let binderOps ← names "binder_ops"
  return { free := Std.HashSet.ofArray free, closedOnly := Std.HashSet.ofArray closed, typed,
           forbidden, forbiddenPrefixes := prefixes,
           baseTypes := Std.HashSet.ofArray (base ++ extraBase),
           scalarTypes := Std.HashSet.ofArray (scalar ++ extraScalar),
           comparisons := Std.HashSet.ofArray comparisons,
           binderOps := Std.HashSet.ofArray binderOps,
           setBuilders := Std.HashSet.ofArray setBuilders }

/-- Audit the answer's value: its parameters are the variables. -/
def auditValue (ans : ConstantInfo) : M Unit := do
  let cfg ← getCfg
  let v ← unfoldOwn ans.value!
  forallTelescope ans.type fun xs _ => do
    for x in xs do
      unless ← isBaseType (← inferType x) do
        finding s!"the answer's parameters must have base types, not `{← ppExpr (← inferType x)}`"
    let body ← zetaReduce (← Core.betaReduce (mkAppN v xs))
    let vars := Std.HashSet.ofList (xs.toList.map (·.fvarId!))
    -- a set-builder at the very top, where the problem allows it
    let b := body.consumeMData
    if let .const c _ := b.getAppFn.consumeMData then
      if cfg.setBuilders.contains c && b.getAppArgs.size == 2 then
        if let .lam n ty inner _ := b.getAppArgs[1]!.consumeMData then
          unless ← isBaseType ty do finding "the set-builder's variable must have a base type"
          modify fun st => { st with used := st.used.insert c }
          withLocalDeclD n ty fun p => walk (inner.instantiate1 p) (vars.insert p.fvarId!)
          return
    walk body vars

/-- Audit `answerName` for the target definition `targetName` (`def Target (answer : T) : Prop`). -/
def run (targetName answerName : Name) (configJson : String)
    (extraBase extraScalar setBuilders : List Name) : MetaM Unit := do
  let env ← getEnv
  let mut findings : Array String := #[]
  let mut used : Array Name := #[]
  match Json.parse configJson >>= (parseConfig · extraBase.toArray extraScalar.toArray setBuilders.toArray) with
  | .error e => findings := findings.push s!"internal: bad allowlist: {e}"
  | .ok cfg =>
    let own := env.getModuleIdx? `Answer
    match env.find? targetName, env.find? answerName with
    | none, _ => findings := findings.push s!"internal: no target definition `{targetName}`"
    | _, none => findings := findings.push s!"Answer.lean must define `{answerName}` (at the root, no namespace)"
    | some tgt, some ans =>
      if own.isNone || env.getModuleIdxFor? answerName != own then
        findings := findings.push s!"`{answerName}` must be defined in Answer.lean"
      let expected := match tgt.type with
        | .forallE _ d _ _ => some d
        | _ => none
      if !ans.levelParams.isEmpty then
        findings := findings.push s!"`{answerName}` must not be universe polymorphic"
      if expected != some ans.type then
        findings := findings.push s!"`{answerName}` must have exactly the type the target expects: {expected.map toString |>.getD "?"}"
      match ans with
      | .defnInfo d =>
        if d.safety != .safe then findings := findings.push s!"`{answerName}` is not a safe definition"
        let ((), st) ← ((auditValue ans).run (cfg, own)).run {}
        findings := findings ++ st.findings
        used := st.used.toArray.qsort (·.toString < ·.toString)
      | _ => findings := findings.push s!"`{answerName}` must be a `def` (or `noncomputable def`)"
  let out := Json.mkObj [
    ("ok", Json.bool findings.isEmpty),
    ("findings", Json.arr (findings.map Json.str)),
    ("constants", Json.arr (used.map fun n => Json.str n.toString))]
  IO.println s!"ANSWER-AUDIT {out.compress}"

end AnswerAudit

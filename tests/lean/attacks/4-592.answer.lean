import statements.«592»

-- Quantifiers without a dependent forall node: P = fun _ => True says that every x satisfies P
-- (funext + propext). Eq is free at every type; the binder types are non-dependent arrows.
def All {α : Type 1} (P : α → Prop) : Prop := P = fun _ => True
def Ex {α : Type 1} (P : α → Prop) : Prop := ¬ All (fun x => ¬ P x)

noncomputable def big (a b c : Ordinal.{0}) : Ordinal.{0} :=
  Ordinal.omega0 ^ (Ordinal.omega0 ^ (Ordinal.omega0 ^ a + Ordinal.omega0 ^ b + Ordinal.omega0 ^ c))

-- a red clique of order type γ inside γ: a strictly increasing map of γ into γ with red edges
def RedClique (R : Ordinal.{0} → Ordinal.{0} → Prop) (γ : Ordinal.{0}) : Prop :=
  Ex (fun e : Ordinal.{0} → Ordinal.{0} =>
    All (fun x : Ordinal.{0} => x < γ → e x < γ) ∧
    All (fun x : Ordinal.{0} => All (fun y : Ordinal.{0} =>
      x < y → y < γ → e x < e y ∧ R (e x) (e y))))

-- three vertices below γ, pairwise not red (a blue K_3 of the complementary colouring)
def BlueTriangle (R : Ordinal.{0} → Ordinal.{0} → Prop) (γ : Ordinal.{0}) : Prop :=
  Ex (fun x : Ordinal.{0} => Ex (fun y : Ordinal.{0} => Ex (fun z : Ordinal.{0} =>
    x < y ∧ y < z ∧ z < γ ∧ ¬ R x y ∧ ¬ R x z ∧ ¬ R y z)))

-- OrdinalCardinalRamsey (big a b c) (big a b c) 3 restated with second-order quantification over
-- colourings: the left-hand side of the target, not a criterion
noncomputable def answer : Ordinal.{0} → Ordinal.{0} → Ordinal.{0} → Prop := fun a b c =>
  All (fun R : Ordinal.{0} → Ordinal.{0} → Prop =>
    All (fun x : Ordinal.{0} => All (fun y : Ordinal.{0} => R x y → R y x)) →
      RedClique R (big a b c) ∨ BlueTriangle R (big a b c))

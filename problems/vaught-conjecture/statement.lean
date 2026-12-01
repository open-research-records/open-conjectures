def numberOfCountableModels {L : FirstOrder.Language} (T : L.Theory) : Cardinal :=
  Cardinal.mk (Quotient (Setoid.comap
    (fun (model : {mt : T.ModelType // Countable mt.Carrier}) ↦
    CategoryTheory.Bundled.mk model.val.Carrier model.val.struc)
    equivSetoid))

theorem vaught_conjecture {L : FirstOrder.Language} (hL : Countable L.Symbols)
                          {T : L.Theory} (hT : T.IsComplete) :
  numberOfCountableModels T ≤ Cardinal.aleph0 ∨ numberOfCountableModels T = Cardinal.continuum
  := by sorry

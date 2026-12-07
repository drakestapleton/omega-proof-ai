-- Deliberate broken-model negative control: fixes n = 0 instead of rounding, rejected by Lean 4 kernel.
theorem reconstructed_exists_lattice_near (x : Space) :
    ∃ n : Lattice, ∀ i : Fin 3, |(x - lattice n) i| ≤ 1 / 2 := by
  refine ⟨fun _ => 0, ?_⟩
  intro i
  change |x i - (0 : ℝ)| ≤ 1 / 2
  linarith

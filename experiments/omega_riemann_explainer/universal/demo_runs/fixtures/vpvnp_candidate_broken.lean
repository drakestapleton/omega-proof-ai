-- Deliberate broken-model negative control: incomplete/wrong tactic rejected by Lean 4 kernel.
theorem reconstructed_bitWordFinEquiv_add_val {j : ℕ} (x y : BitWord j) :
    (bitWordFinEquiv j (x + y)).val = (bitWordFinEquiv j x).val ^^^ (bitWordFinEquiv j y).val := by
  rfl

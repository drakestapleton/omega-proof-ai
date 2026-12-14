import Std

namespace Transfer

-- Mathematical semantics of a bias-only two-feature down matrix.
-- The mount proof is over integers. Floating results are checked by replay.
def bias (feature offset : Int) := feature * 0 + 1 * offset

theorem exactBias (f b : Int) : bias f b = b := by simp [bias]
theorem active (z f b : Int) : z + 1 * bias f b = z + b := by simp [exactBias]
theorem skip (z f b : Int) : z + 0 * bias f b = z := by simp
theorem cleared (f z : Int) : z + bias f 0 = z := by simp [exactBias]

-- Carry composition in the native proof's least-significant-first columns.
theorem carryStep (x y w z c k X Y W Z : Nat)
    (low : x + (y + (c + w)) = z + 10*k)
    (high : X + (Y + (k + W)) = Z) :
    (x + 10*X) + ((y + 10*Y) + (c + (w + 10*W))) = z + 10*Z := by omega

theorem strict (x y k : Nat) (p : x + (1 + k) = y) : x < y := by omega

theorem ppmBound (v : Nat) (h : v ≤ 128000000) :
    (4*v) * 1000000 < 2^64 := by omega

theorem profileSize : (4 * 2 * 256 : Nat) = 2048 := by decide
theorem segments : (513 - 64 + 1 : Nat) = 450 := by decide

structure Panel where
  compiler : Nat
  runtime : Nat
  proof : Nat
  math : Nat

def total (x : Panel) := x.compiler + x.runtime + x.proof + x.math

def pass (b c : Panel) : Prop :=
  100 * total c ≤ 99 * total b ∧ c.proof < b.proof ∧
  c.compiler ≤ b.compiler ∧ c.runtime ≤ b.runtime ∧ c.math ≤ b.math

theorem onePercent (b c : Nat) : 100*c ≤ 99*b ↔ 100*c + b ≤ 100*b := by omega
theorem fixedSize (b c : Nat) :
    100*(512*c) ≤ 99*(512*b) ↔ 100*c ≤ 99*b := by omega

theorem neverOnTie (b c : Panel) (h : b.proof = c.proof) : ¬ pass b c := by
  intro p
  exact (Nat.ne_of_lt p.2.1) h.symm

theorem threshold (b c : Panel) (h : 99*total b < 100*total c) : ¬ pass b c := by
  intro p
  exact (Nat.not_le.mpr h) p.1

def base : Panel := ⟨2451311, 2263161, 4338827, 3249991⟩
def primary : Panel := ⟨2444399, 2255584, 4342912, 3244047⟩
def secondary : Panel := ⟨2447404, 2260474, 4345981, 3246711⟩

theorem sums : total base = 12303290 ∧ total primary = 12286942 ∧
    total secondary = 12300570 := by decide
theorem changes : (total base - total primary) * 1000000 / total base = 1328 ∧
    (total base - total secondary) * 1000000 / total base = 221 := by decide
theorem proofCost : primary.proof = base.proof + 4085 ∧
    secondary.proof = base.proof + 7154 := by decide
theorem refusedPrimary : ¬ pass base primary := threshold _ _ (by decide)
theorem refusedSecondary : ¬ pass base secondary := threshold _ _ (by decide)
theorem failProof (x : Panel) (h : x.proof ≥ base.proof) : ¬ pass base x := by
  intro a
  exact (Nat.not_le.mpr a.2.1) h

#print axioms sums
#print axioms changes
#print axioms proofCost
#print axioms refusedPrimary
#print axioms refusedSecondary
#print axioms failProof
#print axioms exactBias
#print axioms active
#print axioms skip
#print axioms cleared
#print axioms carryStep
#print axioms strict
#print axioms ppmBound
#print axioms profileSize
#print axioms segments
#print axioms onePercent
#print axioms fixedSize
#print axioms neverOnTie
#print axioms threshold

end Transfer

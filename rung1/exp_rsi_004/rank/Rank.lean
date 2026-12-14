import Std
-- SPDX-License-Identifier: Apache-2.0 WITH LLVM-exception
namespace RankOne

-- The payload is the dyadic interpretation of an integer outer product.
def entry (u v : Int) := u * v

theorem minor (a b c d : Int) :
    entry a c * entry b d = entry a d * entry b c := by
  simp only [entry]
  grind

theorem zeroRow (v : Int) : entry 0 v = 0 := by simp [entry]

theorem zeroFeature (x u v : Int) (h : u = 0 ∨ x = 0) :
    x * entry u v = 0 := by
  rcases h with h | h <;> simp [entry, h]

theorem safeMantissa (x y : Nat) (u : x ≤ 40 * 2^20) (v : y ≤ 2^22) :
    x*y < 2^53 := by
  exact Nat.lt_of_le_of_lt (Nat.mul_le_mul u v) (by decide)

theorem bound (u v : Nat) (hu : u ≤ 1600 * 2^40) (hv : v ≤ 2^44) :
    u*v ≤ 1600 * 2^84 := by
  have m := Nat.mul_le_mul hu hv
  exact Nat.le_trans m (by decide)

def leftSq : Nat := 1503549317229945
def rightSq : Nat := 17592120316809

theorem observed : leftSq ≤ 1600 * 2^40 ∧ rightSq ≤ 2^44 ∧
    (36979251^2 * 2^84 < 1000000^2 * leftSq * rightSq ∧
      1000000^2 * leftSq * rightSq < 36979252^2 * 2^84) := by decide

theorem bounded : leftSq * rightSq ≤ 1600 * 2^84 :=
  bound _ _ observed.1 observed.2.1

theorem rowCount : 204 * 384 = 78336 ∧ 204 * 384 * 8 + 8 ≥ 478030 := by decide
theorem payloadSize : 48 + 1770624 * 8 = 14165040 := by decide
theorem beforeLast : 1180416 + 1536 * 384 = 1770240 := by decide

theorem address (j d b : Nat) (hj : j < 1536) (hd : d < 384) (hb : b < 8) :
    let offset := 48 + (1180416 + 384 * j + d) * 8 + b
    48 + 1180416 * 8 ≤ offset ∧ offset < 48 + 1770240 * 8 ∧
      ((offset - 48) / 8 - 1180416) / 384 = j := by
  dsimp
  omega

theorem roundTrip {n : Nat} (a b : Fin n → UInt8) (mask : Fin n → Bool)
    (same : ∀ i, mask i = false → b i = a i) :
    (fun i => if mask i then a i else b i) = a := by
  funext i
  cases h : mask i
  · exact same i h
  · rfl

theorem strict (base edit gain loss n : Nat) (h : edit + loss = base + gain)
    (range : 0 < n ∧ n ≤ 100) (noLoss : loss = 0) (improved : 0 < gain) :
    100 * base + n ≤ 100 * edit := by omega

theorem observedGain : 100 * 0 + 16 ≤ 100 * 6 := by decide

def screen (old new intact : Bool) := old && new && intact
theorem necessary (o n i : Bool) : screen o n i = true ↔
    o = true ∧ n = true ∧ i = true := by simp [screen, and_assoc]

theorem defaultHold (x y : Bool) : screen x y false = false := by simp [screen]

#print axioms minor
#print axioms zeroRow
#print axioms zeroFeature
#print axioms safeMantissa
#print axioms bound
#print axioms observed
#print axioms bounded
#print axioms rowCount
#print axioms payloadSize
#print axioms beforeLast
#print axioms address
#print axioms roundTrip
#print axioms strict
#print axioms observedGain
#print axioms necessary
#print axioms defaultHold
end RankOne

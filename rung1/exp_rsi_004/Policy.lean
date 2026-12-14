import Std

namespace RSI004

def patch (mask : Bool) (parent edited : Nat) := if mask then edited else parent

theorem undo (b : Bool) (x y : Nat) : patch b (patch b x y) x = x := by
  cases b <;> rfl

theorem undoAll {n : Nat} (mask : Fin n → Bool) (x y : Fin n → UInt8) :
    (fun i => if mask i then x i else (if mask i then y i else x i)) = x := by
  funext i
  cases h : mask i <;> rfl

theorem margin (b k : Nat) :
    100 * (b + (k + 1)) = 100 * b + (100 * k + (16 + 84)) := by omega

theorem strictFloor (b a g l : Nat) (paired : a + l = b + g)
    (noLoss : l = 0) (gain : g > 0) : 100 * a ≥ 100 * b + 16 := by omega

def eligible (word retained restored transfer : Bool) : Bool :=
  word && (retained && (restored && transfer))

theorem allRequired (a b c d : Bool) :
    eligible a b c d = true ↔ a = true ∧ b = true ∧ c = true ∧ d = true := by
  simp [eligible]

theorem rivalAlone : eligible false true true true = false := by rfl

theorem noTransfer (a b c : Bool) : eligible a b c false = false := by
  simp [eligible]

theorem positive : eligible true true true true = true := by rfl

#print axioms undo
#print axioms undoAll
#print axioms margin
#print axioms strictFloor
#print axioms allRequired
#print axioms rivalAlone
#print axioms noTransfer
#print axioms positive
end RSI004

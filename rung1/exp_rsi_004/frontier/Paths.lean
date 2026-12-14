import Std

namespace Frontier

-- Integer comparisons and queue conservation over the observed trace.
theorem strictHigh (g r k : Nat)
    (h : r / 4294967296 + (k + 1) = g / 4294967296) : r < g := by omega

theorem bounded (g r v : Int) (lo : r < g) (hi : v ≤ r) : ¬ g ≤ v := by omega

theorem aggregate (x y : Int) (h₁ : -67575715510 ≤ x) (h₂ : 221257468952 ≤ y)
    (h₃ : x + 3*y ≤ 586395156480) : False := by omega

theorem jointValue : (-67575715510 : Int) + 3 * 221257468952 = 596196691346 := by decide

theorem strictGap : (586395156480 : Nat) < 596196691346 := by decide

theorem tieOpen (x : Nat) : ¬ x > x := by omega

theorem zeroUpdate (h v : Int) : h + 0 * v = h := by simp

theorem activeLimit (a : Int) (mulWon : 18363955 * 1000 - 912524 * a > 0) :
    a < 20125 := by omega

theorem newlineLimit (a : Int) (mulWon : 18363955 * 1000 - 524064 * a > 0) :
    a < 35042 := by omega

theorem conservation (exp candidates inactive gaps queued residual : Nat)
    (forest : exp = 8 + queued)
    (split : candidates = inactive + gaps + queued + residual)
    (closed : candidates + 8 = inactive + exp + 15)
    (count : gaps = 14) : residual = 1 := by omega

def accepted (word retained restored transfer : Bool) : Bool :=
  word && (retained && (restored && transfer))

theorem blocked (retained restored transfer : Bool) :
    accepted false retained restored transfer = false := by rfl

#print axioms strictHigh
#print axioms bounded
#print axioms aggregate
#print axioms jointValue
#print axioms strictGap
#print axioms tieOpen
#print axioms zeroUpdate
#print axioms activeLimit
#print axioms newlineLimit
#print axioms conservation
#print axioms blocked
end Frontier

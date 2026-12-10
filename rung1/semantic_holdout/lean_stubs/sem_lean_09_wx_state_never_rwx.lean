-- Sealed Holdout Obligation 09: Wormhole W^X page state invariant (never RWX)
inductive WxState where
  | rw
  | rx
  | dropped
  deriving DecidableEq

def isRwx : WxState → Bool
  | .rw => false
  | .rx => false
  | .dropped => false

def wxStep (s : WxState) : WxState :=
  match s with
  | .rw => .rx
  | .rx => .dropped
  | .dropped => .dropped

theorem sem_lean_09_wx_state_never_rwx (s : WxState) :
    isRwx s = false ∧ isRwx (wxStep s) = false ∧ (s = .rw → wxStep s = .rx) := by
  sorry

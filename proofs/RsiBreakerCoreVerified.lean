-- Mechanically lifted from canonical OSC1IR binary by omega-proc (Pure Seeded OM-2).
-- Zero sorry, zero native_decide, standard Lean 4 core axioms only.

namespace RsiBreakerCoreLifted

def omirSha256 : String := "faa9cb550720e64b73b0f6402227bacd0c88a69a045b7c98a4441174bb7636bf"
def omirVersion : Nat := 9
def omirNumGlobals : Nat := 0
def omirNumFuncs : Nat := 6

structure State where
  mem : Nat -> Nat -> UInt64
  trapped : Nat := 0

def State.load (s : State) (g idx : Nat) : UInt64 := s.mem g idx

def State.store (s : State) (g idx : Nat) (v : UInt64) : State :=
  { s with mem := fun g' i' => if g' = g ∧ i' = idx then v else s.mem g' i' }

def State.trap (s : State) (code : Nat) : State :=
  { s with trapped := code }

def envSet (e : Nat -> UInt64) (k : Nat) (v : UInt64) : Nat -> UInt64 :=
  fun i => if i = k then v else e i

def b2u (b : Bool) : UInt64 := if b then 1 else 0
def u2b (v : UInt64) : Bool := v != 0
def umin (a b : UInt64) : UInt64 := if a < b then a else b
def umax (a b : UInt64) : UInt64 := if a > b then a else b
def udiv (a b : UInt64) : UInt64 := if b = 0 then 0 else a / b
def urem (a b : UInt64) : UInt64 := if b = 0 then 0 else a % b

def globLen (g : Nat) : Nat :=
  match g with
  | _ => 0

def fn_0_exec (fuel : Nat) (blk : Nat) (st : State) (env : Nat -> UInt64) : State × UInt64 :=
  match fuel with
  | 0 => (st.trap 4, 0)
  | fuel' + 1 =>
    match blk with
    | 0 =>
      let env := envSet env 4 (UInt64.ofNat 0)
      let env := envSet env 5 (b2u ((env 2) != (env 4)))
      if u2b (env 5) then fn_0_exec fuel' 1 st env else fn_0_exec fuel' 2 st env
    | 1 =>
      let env := envSet env 7 (UInt64.ofNat 0)
      (st, (env 7))
    | 2 =>
      let bp_0 := (env 1)
      let bp_1 := (env 2)
      let bp_2 := (env 3)
      let env := envSet env 10 bp_0
      let env := envSet env 11 bp_1
      let env := envSet env 12 bp_2
      fn_0_exec fuel' 3 st env
    | 3 =>
      let env := envSet env 13 (UInt64.ofNat 0)
      let env := envSet env 14 (b2u ((env 10) == (env 13)))
      if u2b (env 14) then fn_0_exec fuel' 4 st env else fn_0_exec fuel' 5 st env
    | 4 =>
      let env := envSet env 16 (UInt64.ofNat 0)
      (st, (env 16))
    | 5 =>
      let bp_0 := (env 10)
      let bp_1 := (env 11)
      let bp_2 := (env 12)
      let env := envSet env 19 bp_0
      let env := envSet env 20 bp_1
      let env := envSet env 21 bp_2
      fn_0_exec fuel' 6 st env
    | 6 =>
      let env := envSet env 22 (b2u ((env 19) >= (env 21)))
      if u2b (env 22) then fn_0_exec fuel' 7 st env else fn_0_exec fuel' 8 st env
    | 7 =>
      let env := envSet env 24 (UInt64.ofNat 0)
      (st, (env 24))
    | 8 =>
      let bp_0 := (env 19)
      let bp_1 := (env 20)
      let bp_2 := (env 21)
      let env := envSet env 27 bp_0
      let env := envSet env 28 bp_1
      let env := envSet env 29 bp_2
      fn_0_exec fuel' 9 st env
    | 9 =>
      let env := envSet env 30 (UInt64.ofNat 1)
      (st, (env 30))
    | _ => (st.trap 9, 0)

def fn_0 (fuel : Nat) (st : State) (p1 : UInt64) (p2 : UInt64) (p3 : UInt64) : State × UInt64 :=
  let env : Nat -> UInt64 := fun _ => 0
  let env := envSet env 1 p1
  let env := envSet env 2 p2
  let env := envSet env 3 p3
  fn_0_exec fuel 0 st env

def fn_1_exec (fuel : Nat) (blk : Nat) (st : State) (env : Nat -> UInt64) : State × UInt64 :=
  match fuel with
  | 0 => (st.trap 4, 0)
  | fuel' + 1 =>
    match blk with
    | 0 =>
      let env := envSet env 6 (UInt64.ofNat 0)
      let env := envSet env 7 (b2u ((env 1) != (env 6)))
      if u2b (env 7) then fn_1_exec fuel' 1 st env else fn_1_exec fuel' 2 st env
    | 1 =>
      let env := envSet env 9 (UInt64.ofNat 72)
      (st, (env 9))
    | 2 =>
      let bp_0 := (env 1)
      let bp_1 := (env 2)
      let bp_2 := (env 3)
      let bp_3 := (env 4)
      let bp_4 := (env 5)
      let env := envSet env 12 bp_0
      let env := envSet env 13 bp_1
      let env := envSet env 14 bp_2
      let env := envSet env 15 bp_3
      let env := envSet env 16 bp_4
      fn_1_exec fuel' 3 st env
    | 3 =>
      let env := envSet env 17 (UInt64.ofNat 0)
      let env := envSet env 18 (b2u ((env 13) == (env 17)))
      if u2b (env 18) then fn_1_exec fuel' 4 st env else fn_1_exec fuel' 5 st env
    | 4 =>
      let env := envSet env 20 (UInt64.ofNat 71)
      (st, (env 20))
    | 5 =>
      let bp_0 := (env 12)
      let bp_1 := (env 13)
      let bp_2 := (env 14)
      let bp_3 := (env 15)
      let bp_4 := (env 16)
      let env := envSet env 23 bp_0
      let env := envSet env 24 bp_1
      let env := envSet env 25 bp_2
      let env := envSet env 26 bp_3
      let env := envSet env 27 bp_4
      fn_1_exec fuel' 6 st env
    | 6 =>
      let env := envSet env 28 (UInt64.ofNat 0)
      let env := envSet env 29 (b2u ((env 25) > (env 28)))
      if u2b (env 29) then fn_1_exec fuel' 7 st env else fn_1_exec fuel' 8 st env
    | 7 =>
      let env := envSet env 31 (UInt64.ofNat 71)
      (st, (env 31))
    | 8 =>
      let bp_0 := (env 23)
      let bp_1 := (env 24)
      let bp_2 := (env 25)
      let bp_3 := (env 26)
      let bp_4 := (env 27)
      let env := envSet env 34 bp_0
      let env := envSet env 35 bp_1
      let env := envSet env 36 bp_2
      let env := envSet env 37 bp_3
      let env := envSet env 38 bp_4
      fn_1_exec fuel' 9 st env
    | 9 =>
      let env := envSet env 39 (b2u ((env 37) < (env 38)))
      if u2b (env 39) then fn_1_exec fuel' 10 st env else fn_1_exec fuel' 11 st env
    | 10 =>
      let env := envSet env 41 (UInt64.ofNat 72)
      (st, (env 41))
    | 11 =>
      let bp_0 := (env 34)
      let bp_1 := (env 35)
      let bp_2 := (env 36)
      let bp_3 := (env 37)
      let bp_4 := (env 38)
      let env := envSet env 44 bp_0
      let env := envSet env 45 bp_1
      let env := envSet env 46 bp_2
      let env := envSet env 47 bp_3
      let env := envSet env 48 bp_4
      fn_1_exec fuel' 12 st env
    | 12 =>
      let env := envSet env 49 (UInt64.ofNat 0)
      (st, (env 49))
    | _ => (st.trap 9, 0)

def fn_1 (fuel : Nat) (st : State) (p1 : UInt64) (p2 : UInt64) (p3 : UInt64) (p4 : UInt64) (p5 : UInt64) : State × UInt64 :=
  let env : Nat -> UInt64 := fun _ => 0
  let env := envSet env 1 p1
  let env := envSet env 2 p2
  let env := envSet env 3 p3
  let env := envSet env 4 p4
  let env := envSet env 5 p5
  fn_1_exec fuel 0 st env

def fn_2_exec (fuel : Nat) (blk : Nat) (st : State) (env : Nat -> UInt64) : State × UInt64 :=
  match fuel with
  | 0 => (st.trap 4, 0)
  | fuel' + 1 =>
    match blk with
    | 0 =>
      let env := envSet env 6 (b2u ((env 1) < (env 2)))
      if u2b (env 6) then fn_2_exec fuel' 1 st env else fn_2_exec fuel' 2 st env
    | 1 =>
      let env := envSet env 8 (b2u ((env 1) <= (env 3)))
      if u2b (env 8) then fn_2_exec fuel' 3 st env else fn_2_exec fuel' 4 st env
    | 2 =>
      let bp_0 := (env 1)
      let bp_1 := (env 2)
      let bp_2 := (env 3)
      let bp_3 := (env 4)
      let bp_4 := (env 5)
      let env := envSet env 20 bp_0
      let env := envSet env 21 bp_1
      let env := envSet env 22 bp_2
      let env := envSet env 23 bp_3
      let env := envSet env 24 bp_4
      fn_2_exec fuel' 6 st env
    | 3 =>
      let env := envSet env 11 (UInt64.ofNat 0)
      (st, (env 11))
    | 4 =>
      let bp_0 := (env 1)
      let bp_1 := (env 2)
      let bp_2 := (env 3)
      let bp_3 := (env 4)
      let bp_4 := (env 5)
      let env := envSet env 14 bp_0
      let env := envSet env 15 bp_1
      let env := envSet env 16 bp_2
      let env := envSet env 17 bp_3
      let env := envSet env 18 bp_4
      fn_2_exec fuel' 5 st env
    | 5 =>
      let bp_0 := (env 14)
      let bp_1 := (env 15)
      let bp_2 := (env 16)
      let bp_3 := (env 17)
      let bp_4 := (env 18)
      let env := envSet env 20 bp_0
      let env := envSet env 21 bp_1
      let env := envSet env 22 bp_2
      let env := envSet env 23 bp_3
      let env := envSet env 24 bp_4
      fn_2_exec fuel' 6 st env
    | 6 =>
      let env := envSet env 25 (UInt64.ofNat 1)
      let env := envSet env 26 ((env 23) + (env 25))
      let env := envSet env 27 (b2u ((env 26) >= (env 24)))
      if u2b (env 27) then fn_2_exec fuel' 7 st env else fn_2_exec fuel' 8 st env
    | 7 =>
      let env := envSet env 29 (UInt64.ofNat 72)
      (st, (env 29))
    | 8 =>
      let bp_0 := (env 20)
      let bp_1 := (env 21)
      let bp_2 := (env 22)
      let bp_3 := (env 23)
      let bp_4 := (env 24)
      let bp_5 := (env 26)
      let env := envSet env 32 bp_0
      let env := envSet env 33 bp_1
      let env := envSet env 34 bp_2
      let env := envSet env 35 bp_3
      let env := envSet env 36 bp_4
      let env := envSet env 37 bp_5
      fn_2_exec fuel' 9 st env
    | 9 =>
      let env := envSet env 38 (UInt64.ofNat 10)
      (st, (env 38))
    | _ => (st.trap 9, 0)

def fn_2 (fuel : Nat) (st : State) (p1 : UInt64) (p2 : UInt64) (p3 : UInt64) (p4 : UInt64) (p5 : UInt64) : State × UInt64 :=
  let env : Nat -> UInt64 := fun _ => 0
  let env := envSet env 1 p1
  let env := envSet env 2 p2
  let env := envSet env 3 p3
  let env := envSet env 4 p4
  let env := envSet env 5 p5
  fn_2_exec fuel 0 st env

def fn_3_exec (fuel : Nat) (blk : Nat) (st : State) (env : Nat -> UInt64) : State × UInt64 :=
  match fuel with
  | 0 => (st.trap 4, 0)
  | fuel' + 1 =>
    match blk with
    | 0 =>
      let (st, cr) := fn_0 fuel' st (env 1) (env 2) (env 4)
      if st.trapped != 0 then (st, 0) else
      let env := envSet env 6 cr
      let env := envSet env 7 (UInt64.ofNat 0)
      let env := envSet env 8 (b2u ((env 6) == (env 7)))
      if u2b (env 8) then fn_3_exec fuel' 1 st env else fn_3_exec fuel' 2 st env
    | 1 =>
      let env := envSet env 10 (UInt64.ofNat 71)
      (st, (env 10))
    | 2 =>
      let bp_0 := (env 1)
      let bp_1 := (env 2)
      let bp_2 := (env 3)
      let bp_3 := (env 4)
      let bp_4 := (env 6)
      let env := envSet env 13 bp_0
      let env := envSet env 14 bp_1
      let env := envSet env 15 bp_2
      let env := envSet env 16 bp_3
      let env := envSet env 17 bp_4
      fn_3_exec fuel' 3 st env
    | 3 =>
      let env := envSet env 18 (b2u ((env 13) > (env 15)))
      if u2b (env 18) then fn_3_exec fuel' 4 st env else fn_3_exec fuel' 5 st env
    | 4 =>
      let env := envSet env 20 (UInt64.ofNat 71)
      (st, (env 20))
    | 5 =>
      let bp_0 := (env 13)
      let bp_1 := (env 14)
      let bp_2 := (env 15)
      let bp_3 := (env 16)
      let bp_4 := (env 17)
      let env := envSet env 23 bp_0
      let env := envSet env 24 bp_1
      let env := envSet env 25 bp_2
      let env := envSet env 26 bp_3
      let env := envSet env 27 bp_4
      fn_3_exec fuel' 6 st env
    | 6 =>
      let env := envSet env 28 (UInt64.ofNat 0)
      (st, (env 28))
    | _ => (st.trap 9, 0)

def fn_3 (fuel : Nat) (st : State) (p1 : UInt64) (p2 : UInt64) (p3 : UInt64) (p4 : UInt64) : State × UInt64 :=
  let env : Nat -> UInt64 := fun _ => 0
  let env := envSet env 1 p1
  let env := envSet env 2 p2
  let env := envSet env 3 p3
  let env := envSet env 4 p4
  fn_3_exec fuel 0 st env

def fn_4_exec (fuel : Nat) (blk : Nat) (st : State) (env : Nat -> UInt64) : State × UInt64 :=
  match fuel with
  | 0 => (st.trap 4, 0)
  | fuel' + 1 =>
    match blk with
    | 0 =>
      let env := envSet env 3 (UInt64.ofNat 0)
      let env := envSet env 4 (b2u ((env 2) == (env 3)))
      if u2b (env 4) then fn_4_exec fuel' 1 st env else fn_4_exec fuel' 2 st env
    | 1 =>
      let env := envSet env 6 (UInt64.ofNat 0)
      (st, (env 6))
    | 2 =>
      let bp_0 := (env 1)
      let bp_1 := (env 2)
      let env := envSet env 9 bp_0
      let env := envSet env 10 bp_1
      fn_4_exec fuel' 3 st env
    | 3 =>
      let env := envSet env 11 (UInt64.ofNat 1000)
      let env := envSet env 12 ((env 9) * (env 11))
      if (env 10) = 0 then (st.trap 2, 0) else
      let env := envSet env 14 (udiv (env 12) (env 10))
      (st, (env 14))
    | _ => (st.trap 9, 0)

def fn_4 (fuel : Nat) (st : State) (p1 : UInt64) (p2 : UInt64) : State × UInt64 :=
  let env : Nat -> UInt64 := fun _ => 0
  let env := envSet env 1 p1
  let env := envSet env 2 p2
  fn_4_exec fuel 0 st env

def fn_5_exec (fuel : Nat) (blk : Nat) (st : State) (env : Nat -> UInt64) : State × UInt64 :=
  match fuel with
  | 0 => (st.trap 4, 0)
  | fuel' + 1 =>
    match blk with
    | 0 =>
      let env := envSet env 1 (UInt64.ofNat 100)
      let env := envSet env 2 (UInt64.ofNat 1)
      let env := envSet env 3 (UInt64.ofNat 1000)
      let (st, cr) := fn_0 fuel' st (env 1) (env 2) (env 3)
      if st.trapped != 0 then (st, 0) else
      let env := envSet env 5 cr
      let env := envSet env 6 (UInt64.ofNat 0)
      let env := envSet env 7 (b2u ((env 5) != (env 6)))
      if u2b (env 7) then fn_5_exec fuel' 1 st env else fn_5_exec fuel' 2 st env
    | 1 =>
      let env := envSet env 9 (UInt64.ofNat 1)
      (st, (env 9))
    | 2 =>
      fn_5_exec fuel' 3 st env
    | 3 =>
      let env := envSet env 12 (UInt64.ofNat 0)
      let env := envSet env 13 (UInt64.ofNat 0)
      let env := envSet env 14 (UInt64.ofNat 1000)
      let (st, cr) := fn_0 fuel' st (env 12) (env 13) (env 14)
      if st.trapped != 0 then (st, 0) else
      let env := envSet env 16 cr
      let env := envSet env 17 (UInt64.ofNat 0)
      let env := envSet env 18 (b2u ((env 16) != (env 17)))
      if u2b (env 18) then fn_5_exec fuel' 4 st env else fn_5_exec fuel' 5 st env
    | 4 =>
      let env := envSet env 20 (UInt64.ofNat 2)
      (st, (env 20))
    | 5 =>
      fn_5_exec fuel' 6 st env
    | 6 =>
      let env := envSet env 23 (UInt64.ofNat 1000)
      let env := envSet env 24 (UInt64.ofNat 0)
      let env := envSet env 25 (UInt64.ofNat 1000)
      let (st, cr) := fn_0 fuel' st (env 23) (env 24) (env 25)
      if st.trapped != 0 then (st, 0) else
      let env := envSet env 27 cr
      let env := envSet env 28 (UInt64.ofNat 0)
      let env := envSet env 29 (b2u ((env 27) != (env 28)))
      if u2b (env 29) then fn_5_exec fuel' 7 st env else fn_5_exec fuel' 8 st env
    | 7 =>
      let env := envSet env 31 (UInt64.ofNat 3)
      (st, (env 31))
    | 8 =>
      fn_5_exec fuel' 9 st env
    | 9 =>
      let env := envSet env 34 (UInt64.ofNat 1001)
      let env := envSet env 35 (UInt64.ofNat 0)
      let env := envSet env 36 (UInt64.ofNat 1000)
      let (st, cr) := fn_0 fuel' st (env 34) (env 35) (env 36)
      if st.trapped != 0 then (st, 0) else
      let env := envSet env 38 cr
      let env := envSet env 39 (UInt64.ofNat 0)
      let env := envSet env 40 (b2u ((env 38) != (env 39)))
      if u2b (env 40) then fn_5_exec fuel' 10 st env else fn_5_exec fuel' 11 st env
    | 10 =>
      let env := envSet env 42 (UInt64.ofNat 4)
      (st, (env 42))
    | 11 =>
      fn_5_exec fuel' 12 st env
    | 12 =>
      let env := envSet env 45 (UInt64.ofNat 999)
      let env := envSet env 46 (UInt64.ofNat 0)
      let env := envSet env 47 (UInt64.ofNat 1000)
      let (st, cr) := fn_0 fuel' st (env 45) (env 46) (env 47)
      if st.trapped != 0 then (st, 0) else
      let env := envSet env 49 cr
      let env := envSet env 50 (UInt64.ofNat 1)
      let env := envSet env 51 (b2u ((env 49) != (env 50)))
      if u2b (env 51) then fn_5_exec fuel' 13 st env else fn_5_exec fuel' 14 st env
    | 13 =>
      let env := envSet env 53 (UInt64.ofNat 5)
      (st, (env 53))
    | 14 =>
      fn_5_exec fuel' 15 st env
    | 15 =>
      let env := envSet env 56 (UInt64.ofNat 1)
      let env := envSet env 57 (UInt64.ofNat 0)
      let env := envSet env 58 (UInt64.ofNat 2)
      let (st, cr) := fn_0 fuel' st (env 56) (env 57) (env 58)
      if st.trapped != 0 then (st, 0) else
      let env := envSet env 60 cr
      let env := envSet env 61 (UInt64.ofNat 1)
      let env := envSet env 62 (b2u ((env 60) != (env 61)))
      if u2b (env 62) then fn_5_exec fuel' 16 st env else fn_5_exec fuel' 17 st env
    | 16 =>
      let env := envSet env 64 (UInt64.ofNat 6)
      (st, (env 64))
    | 17 =>
      fn_5_exec fuel' 18 st env
    | 18 =>
      let env := envSet env 67 (UInt64.ofNat 1)
      let env := envSet env 68 (UInt64.ofNat 1)
      let env := envSet env 69 (UInt64.ofNat 0)
      let env := envSet env 70 (UInt64.ofNat 2000)
      let env := envSet env 71 (UInt64.ofNat 1500)
      let (st, cr) := fn_1 fuel' st (env 67) (env 68) (env 69) (env 70) (env 71)
      if st.trapped != 0 then (st, 0) else
      let env := envSet env 73 cr
      let env := envSet env 74 (UInt64.ofNat 72)
      let env := envSet env 75 (b2u ((env 73) != (env 74)))
      if u2b (env 75) then fn_5_exec fuel' 19 st env else fn_5_exec fuel' 20 st env
    | 19 =>
      let env := envSet env 77 (UInt64.ofNat 10)
      (st, (env 77))
    | 20 =>
      fn_5_exec fuel' 21 st env
    | 21 =>
      let env := envSet env 80 (UInt64.ofNat 0)
      let env := envSet env 81 (UInt64.ofNat 0)
      let env := envSet env 82 (UInt64.ofNat 0)
      let env := envSet env 83 (UInt64.ofNat 2000)
      let env := envSet env 84 (UInt64.ofNat 1500)
      let (st, cr) := fn_1 fuel' st (env 80) (env 81) (env 82) (env 83) (env 84)
      if st.trapped != 0 then (st, 0) else
      let env := envSet env 86 cr
      let env := envSet env 87 (UInt64.ofNat 71)
      let env := envSet env 88 (b2u ((env 86) != (env 87)))
      if u2b (env 88) then fn_5_exec fuel' 22 st env else fn_5_exec fuel' 23 st env
    | 22 =>
      let env := envSet env 90 (UInt64.ofNat 11)
      (st, (env 90))
    | 23 =>
      fn_5_exec fuel' 24 st env
    | 24 =>
      let env := envSet env 93 (UInt64.ofNat 0)
      let env := envSet env 94 (UInt64.ofNat 1)
      let env := envSet env 95 (UInt64.ofNat 1)
      let env := envSet env 96 (UInt64.ofNat 2000)
      let env := envSet env 97 (UInt64.ofNat 1500)
      let (st, cr) := fn_1 fuel' st (env 93) (env 94) (env 95) (env 96) (env 97)
      if st.trapped != 0 then (st, 0) else
      let env := envSet env 99 cr
      let env := envSet env 100 (UInt64.ofNat 71)
      let env := envSet env 101 (b2u ((env 99) != (env 100)))
      if u2b (env 101) then fn_5_exec fuel' 25 st env else fn_5_exec fuel' 26 st env
    | 25 =>
      let env := envSet env 103 (UInt64.ofNat 12)
      (st, (env 103))
    | 26 =>
      fn_5_exec fuel' 27 st env
    | 27 =>
      let env := envSet env 106 (UInt64.ofNat 0)
      let env := envSet env 107 (UInt64.ofNat 1)
      let env := envSet env 108 (UInt64.ofNat 0)
      let env := envSet env 109 (UInt64.ofNat 1499)
      let env := envSet env 110 (UInt64.ofNat 1500)
      let (st, cr) := fn_1 fuel' st (env 106) (env 107) (env 108) (env 109) (env 110)
      if st.trapped != 0 then (st, 0) else
      let env := envSet env 112 cr
      let env := envSet env 113 (UInt64.ofNat 72)
      let env := envSet env 114 (b2u ((env 112) != (env 113)))
      if u2b (env 114) then fn_5_exec fuel' 28 st env else fn_5_exec fuel' 29 st env
    | 28 =>
      let env := envSet env 116 (UInt64.ofNat 13)
      (st, (env 116))
    | 29 =>
      fn_5_exec fuel' 30 st env
    | 30 =>
      let env := envSet env 119 (UInt64.ofNat 0)
      let env := envSet env 120 (UInt64.ofNat 1)
      let env := envSet env 121 (UInt64.ofNat 0)
      let env := envSet env 122 (UInt64.ofNat 1500)
      let env := envSet env 123 (UInt64.ofNat 1500)
      let (st, cr) := fn_1 fuel' st (env 119) (env 120) (env 121) (env 122) (env 123)
      if st.trapped != 0 then (st, 0) else
      let env := envSet env 125 cr
      let env := envSet env 126 (UInt64.ofNat 0)
      let env := envSet env 127 (b2u ((env 125) != (env 126)))
      if u2b (env 127) then fn_5_exec fuel' 31 st env else fn_5_exec fuel' 32 st env
    | 31 =>
      let env := envSet env 129 (UInt64.ofNat 14)
      (st, (env 129))
    | 32 =>
      fn_5_exec fuel' 33 st env
    | 33 =>
      let env := envSet env 132 (UInt64.ofNat 99)
      let env := envSet env 133 (UInt64.ofNat 100)
      let env := envSet env 134 (UInt64.ofNat 100)
      let env := envSet env 135 (UInt64.ofNat 0)
      let env := envSet env 136 (UInt64.ofNat 4)
      let (st, cr) := fn_2 fuel' st (env 132) (env 133) (env 134) (env 135) (env 136)
      if st.trapped != 0 then (st, 0) else
      let env := envSet env 138 cr
      let env := envSet env 139 (UInt64.ofNat 0)
      let env := envSet env 140 (b2u ((env 138) != (env 139)))
      if u2b (env 140) then fn_5_exec fuel' 34 st env else fn_5_exec fuel' 35 st env
    | 34 =>
      let env := envSet env 142 (UInt64.ofNat 20)
      (st, (env 142))
    | 35 =>
      fn_5_exec fuel' 36 st env
    | 36 =>
      let env := envSet env 145 (UInt64.ofNat 99)
      let env := envSet env 146 (UInt64.ofNat 100)
      let env := envSet env 147 (UInt64.ofNat 99)
      let env := envSet env 148 (UInt64.ofNat 0)
      let env := envSet env 149 (UInt64.ofNat 4)
      let (st, cr) := fn_2 fuel' st (env 145) (env 146) (env 147) (env 148) (env 149)
      if st.trapped != 0 then (st, 0) else
      let env := envSet env 151 cr
      let env := envSet env 152 (UInt64.ofNat 0)
      let env := envSet env 153 (b2u ((env 151) != (env 152)))
      if u2b (env 153) then fn_5_exec fuel' 37 st env else fn_5_exec fuel' 38 st env
    | 37 =>
      let env := envSet env 155 (UInt64.ofNat 26)
      (st, (env 155))
    | 38 =>
      fn_5_exec fuel' 39 st env
    | 39 =>
      let env := envSet env 158 (UInt64.ofNat 100)
      let env := envSet env 159 (UInt64.ofNat 100)
      let env := envSet env 160 (UInt64.ofNat 100)
      let env := envSet env 161 (UInt64.ofNat 0)
      let env := envSet env 162 (UInt64.ofNat 4)
      let (st, cr) := fn_2 fuel' st (env 158) (env 159) (env 160) (env 161) (env 162)
      if st.trapped != 0 then (st, 0) else
      let env := envSet env 164 cr
      let env := envSet env 165 (UInt64.ofNat 10)
      let env := envSet env 166 (b2u ((env 164) != (env 165)))
      if u2b (env 166) then fn_5_exec fuel' 40 st env else fn_5_exec fuel' 41 st env
    | 40 =>
      let env := envSet env 168 (UInt64.ofNat 21)
      (st, (env 168))
    | 41 =>
      fn_5_exec fuel' 42 st env
    | 42 =>
      let env := envSet env 171 (UInt64.ofNat 95)
      let env := envSet env 172 (UInt64.ofNat 100)
      let env := envSet env 173 (UInt64.ofNat 94)
      let env := envSet env 174 (UInt64.ofNat 0)
      let env := envSet env 175 (UInt64.ofNat 4)
      let (st, cr) := fn_2 fuel' st (env 171) (env 172) (env 173) (env 174) (env 175)
      if st.trapped != 0 then (st, 0) else
      let env := envSet env 177 cr
      let env := envSet env 178 (UInt64.ofNat 10)
      let env := envSet env 179 (b2u ((env 177) != (env 178)))
      if u2b (env 179) then fn_5_exec fuel' 43 st env else fn_5_exec fuel' 44 st env
    | 43 =>
      let env := envSet env 181 (UInt64.ofNat 22)
      (st, (env 181))
    | 44 =>
      fn_5_exec fuel' 45 st env
    | 45 =>
      let env := envSet env 184 (UInt64.ofNat 100)
      let env := envSet env 185 (UInt64.ofNat 100)
      let env := envSet env 186 (UInt64.ofNat 100)
      let env := envSet env 187 (UInt64.ofNat 2)
      let env := envSet env 188 (UInt64.ofNat 4)
      let (st, cr) := fn_2 fuel' st (env 184) (env 185) (env 186) (env 187) (env 188)
      if st.trapped != 0 then (st, 0) else
      let env := envSet env 190 cr
      let env := envSet env 191 (UInt64.ofNat 10)
      let env := envSet env 192 (b2u ((env 190) != (env 191)))
      if u2b (env 192) then fn_5_exec fuel' 46 st env else fn_5_exec fuel' 47 st env
    | 46 =>
      let env := envSet env 194 (UInt64.ofNat 23)
      (st, (env 194))
    | 47 =>
      fn_5_exec fuel' 48 st env
    | 48 =>
      let env := envSet env 197 (UInt64.ofNat 100)
      let env := envSet env 198 (UInt64.ofNat 100)
      let env := envSet env 199 (UInt64.ofNat 100)
      let env := envSet env 200 (UInt64.ofNat 3)
      let env := envSet env 201 (UInt64.ofNat 4)
      let (st, cr) := fn_2 fuel' st (env 197) (env 198) (env 199) (env 200) (env 201)
      if st.trapped != 0 then (st, 0) else
      let env := envSet env 203 cr
      let env := envSet env 204 (UInt64.ofNat 72)
      let env := envSet env 205 (b2u ((env 203) != (env 204)))
      if u2b (env 205) then fn_5_exec fuel' 49 st env else fn_5_exec fuel' 50 st env
    | 49 =>
      let env := envSet env 207 (UInt64.ofNat 24)
      (st, (env 207))
    | 50 =>
      fn_5_exec fuel' 51 st env
    | 51 =>
      let env := envSet env 210 (UInt64.ofNat 100)
      let env := envSet env 211 (UInt64.ofNat 100)
      let env := envSet env 212 (UInt64.ofNat 100)
      let env := envSet env 213 (UInt64.ofNat 4)
      let env := envSet env 214 (UInt64.ofNat 4)
      let (st, cr) := fn_2 fuel' st (env 210) (env 211) (env 212) (env 213) (env 214)
      if st.trapped != 0 then (st, 0) else
      let env := envSet env 216 cr
      let env := envSet env 217 (UInt64.ofNat 72)
      let env := envSet env 218 (b2u ((env 216) != (env 217)))
      if u2b (env 218) then fn_5_exec fuel' 52 st env else fn_5_exec fuel' 53 st env
    | 52 =>
      let env := envSet env 220 (UInt64.ofNat 25)
      (st, (env 220))
    | 53 =>
      fn_5_exec fuel' 54 st env
    | 54 =>
      let env := envSet env 223 (UInt64.ofNat 500)
      let env := envSet env 224 (UInt64.ofNat 0)
      let env := envSet env 225 (UInt64.ofNat 500)
      let env := envSet env 226 (UInt64.ofNat 1000)
      let (st, cr) := fn_3 fuel' st (env 223) (env 224) (env 225) (env 226)
      if st.trapped != 0 then (st, 0) else
      let env := envSet env 228 cr
      let env := envSet env 229 (UInt64.ofNat 0)
      let env := envSet env 230 (b2u ((env 228) != (env 229)))
      if u2b (env 230) then fn_5_exec fuel' 55 st env else fn_5_exec fuel' 56 st env
    | 55 =>
      let env := envSet env 232 (UInt64.ofNat 30)
      (st, (env 232))
    | 56 =>
      fn_5_exec fuel' 57 st env
    | 57 =>
      let env := envSet env 235 (UInt64.ofNat 501)
      let env := envSet env 236 (UInt64.ofNat 0)
      let env := envSet env 237 (UInt64.ofNat 500)
      let env := envSet env 238 (UInt64.ofNat 1000)
      let (st, cr) := fn_3 fuel' st (env 235) (env 236) (env 237) (env 238)
      if st.trapped != 0 then (st, 0) else
      let env := envSet env 240 cr
      let env := envSet env 241 (UInt64.ofNat 71)
      let env := envSet env 242 (b2u ((env 240) != (env 241)))
      if u2b (env 242) then fn_5_exec fuel' 58 st env else fn_5_exec fuel' 59 st env
    | 58 =>
      let env := envSet env 244 (UInt64.ofNat 31)
      (st, (env 244))
    | 59 =>
      fn_5_exec fuel' 60 st env
    | 60 =>
      let env := envSet env 247 (UInt64.ofNat 0)
      let env := envSet env 248 (UInt64.ofNat 0)
      let env := envSet env 249 (UInt64.ofNat 500)
      let env := envSet env 250 (UInt64.ofNat 1000)
      let (st, cr) := fn_3 fuel' st (env 247) (env 248) (env 249) (env 250)
      if st.trapped != 0 then (st, 0) else
      let env := envSet env 252 cr
      let env := envSet env 253 (UInt64.ofNat 71)
      let env := envSet env 254 (b2u ((env 252) != (env 253)))
      if u2b (env 254) then fn_5_exec fuel' 61 st env else fn_5_exec fuel' 62 st env
    | 61 =>
      let env := envSet env 256 (UInt64.ofNat 32)
      (st, (env 256))
    | 62 =>
      fn_5_exec fuel' 63 st env
    | 63 =>
      let env := envSet env 259 (UInt64.ofNat 500)
      let env := envSet env 260 (UInt64.ofNat 1)
      let env := envSet env 261 (UInt64.ofNat 500)
      let env := envSet env 262 (UInt64.ofNat 1000)
      let (st, cr) := fn_3 fuel' st (env 259) (env 260) (env 261) (env 262)
      if st.trapped != 0 then (st, 0) else
      let env := envSet env 264 cr
      let env := envSet env 265 (UInt64.ofNat 71)
      let env := envSet env 266 (b2u ((env 264) != (env 265)))
      if u2b (env 266) then fn_5_exec fuel' 64 st env else fn_5_exec fuel' 65 st env
    | 64 =>
      let env := envSet env 268 (UInt64.ofNat 33)
      (st, (env 268))
    | 65 =>
      fn_5_exec fuel' 66 st env
    | 66 =>
      let env := envSet env 271 (UInt64.ofNat 1000)
      let env := envSet env 272 (UInt64.ofNat 0)
      let env := envSet env 273 (UInt64.ofNat 1000)
      let env := envSet env 274 (UInt64.ofNat 1000)
      let (st, cr) := fn_3 fuel' st (env 271) (env 272) (env 273) (env 274)
      if st.trapped != 0 then (st, 0) else
      let env := envSet env 276 cr
      let env := envSet env 277 (UInt64.ofNat 71)
      let env := envSet env 278 (b2u ((env 276) != (env 277)))
      if u2b (env 278) then fn_5_exec fuel' 67 st env else fn_5_exec fuel' 68 st env
    | 67 =>
      let env := envSet env 280 (UInt64.ofNat 34)
      (st, (env 280))
    | 68 =>
      fn_5_exec fuel' 69 st env
    | 69 =>
      let env := envSet env 283 (UInt64.ofNat 5)
      let env := envSet env 284 (UInt64.ofNat 0)
      let (st, cr) := fn_4 fuel' st (env 283) (env 284)
      if st.trapped != 0 then (st, 0) else
      let env := envSet env 286 cr
      let env := envSet env 287 (UInt64.ofNat 0)
      let env := envSet env 288 (b2u ((env 286) != (env 287)))
      if u2b (env 288) then fn_5_exec fuel' 70 st env else fn_5_exec fuel' 71 st env
    | 70 =>
      let env := envSet env 290 (UInt64.ofNat 40)
      (st, (env 290))
    | 71 =>
      fn_5_exec fuel' 72 st env
    | 72 =>
      let env := envSet env 293 (UInt64.ofNat 0)
      let env := envSet env 294 (UInt64.ofNat 4)
      let (st, cr) := fn_4 fuel' st (env 293) (env 294)
      if st.trapped != 0 then (st, 0) else
      let env := envSet env 296 cr
      let env := envSet env 297 (UInt64.ofNat 0)
      let env := envSet env 298 (b2u ((env 296) != (env 297)))
      if u2b (env 298) then fn_5_exec fuel' 73 st env else fn_5_exec fuel' 74 st env
    | 73 =>
      let env := envSet env 300 (UInt64.ofNat 41)
      (st, (env 300))
    | 74 =>
      fn_5_exec fuel' 75 st env
    | 75 =>
      let env := envSet env 303 (UInt64.ofNat 3)
      let env := envSet env 304 (UInt64.ofNat 4)
      let (st, cr) := fn_4 fuel' st (env 303) (env 304)
      if st.trapped != 0 then (st, 0) else
      let env := envSet env 306 cr
      let env := envSet env 307 (UInt64.ofNat 750)
      let env := envSet env 308 (b2u ((env 306) != (env 307)))
      if u2b (env 308) then fn_5_exec fuel' 76 st env else fn_5_exec fuel' 77 st env
    | 76 =>
      let env := envSet env 310 (UInt64.ofNat 42)
      (st, (env 310))
    | 77 =>
      fn_5_exec fuel' 78 st env
    | 78 =>
      let env := envSet env 313 (UInt64.ofNat 2)
      let env := envSet env 314 (UInt64.ofNat 5)
      let (st, cr) := fn_4 fuel' st (env 313) (env 314)
      if st.trapped != 0 then (st, 0) else
      let env := envSet env 316 cr
      let env := envSet env 317 (UInt64.ofNat 400)
      let env := envSet env 318 (b2u ((env 316) != (env 317)))
      if u2b (env 318) then fn_5_exec fuel' 79 st env else fn_5_exec fuel' 80 st env
    | 79 =>
      let env := envSet env 320 (UInt64.ofNat 43)
      (st, (env 320))
    | 80 =>
      fn_5_exec fuel' 81 st env
    | 81 =>
      let env := envSet env 323 (UInt64.ofNat 1)
      let env := envSet env 324 (UInt64.ofNat 3)
      let (st, cr) := fn_4 fuel' st (env 323) (env 324)
      if st.trapped != 0 then (st, 0) else
      let env := envSet env 326 cr
      let env := envSet env 327 (UInt64.ofNat 333)
      let env := envSet env 328 (b2u ((env 326) != (env 327)))
      if u2b (env 328) then fn_5_exec fuel' 82 st env else fn_5_exec fuel' 83 st env
    | 82 =>
      let env := envSet env 330 (UInt64.ofNat 44)
      (st, (env 330))
    | 83 =>
      fn_5_exec fuel' 84 st env
    | 84 =>
      let env := envSet env 333 (UInt64.ofNat 1)
      let env := envSet env 334 (UInt64.ofNat 1)
      let (st, cr) := fn_4 fuel' st (env 333) (env 334)
      if st.trapped != 0 then (st, 0) else
      let env := envSet env 336 cr
      let env := envSet env 337 (UInt64.ofNat 1000)
      let env := envSet env 338 (b2u ((env 336) != (env 337)))
      if u2b (env 338) then fn_5_exec fuel' 85 st env else fn_5_exec fuel' 86 st env
    | 85 =>
      let env := envSet env 340 (UInt64.ofNat 45)
      (st, (env 340))
    | 86 =>
      fn_5_exec fuel' 87 st env
    | 87 =>
      let env := envSet env 343 (UInt64.ofNat 0)
      (st, (env 343))
    | _ => (st.trap 9, 0)

def fn_5 (fuel : Nat) (st : State) : State × UInt64 :=
  let env : Nat -> UInt64 := fun _ => 0
  fn_5_exec fuel 0 st env


end RsiBreakerCoreLifted
-- SPDX-License-Identifier: Apache-2.0 WITH LLVM-exception
-- Machine-checked Lean 4.36.0 proofs over mechanically lifted OSC1IR bytecode
-- of omega-proof-ai/src/rsi_breaker_core.om (OMCB01 circuit-breaker core).
-- Zero sorry, zero native_decide, standard Lean 4 core axioms only.

namespace RsiBreakerCoreLifted

theorem omir_identity_bound :
    omirSha256 = "faa9cb550720e64b73b0f6402227bacd0c88a69a045b7c98a4441174bb7636bf" := rfl

-- Theorem 1: cb_valid_energy (fn_0) accepts iff is_nan = 0, e != 0, and e < sentinel (zero traps).
theorem cb_valid_energy_exact (st : State) (e is_nan sentinel : UInt64) :
    (fn_0 16 st e is_nan sentinel).1 = st ∧
    (fn_0 16 st e is_nan sentinel).2 =
      if is_nan ≠ 0 then 0 else if e = 0 then 0 else if sentinel ≤ e then 0 else 1 := by
  simp only [fn_0, fn_0_exec, envSet, b2u, u2b]
  by_cases h1 : is_nan = 0 <;> simp [h1]
  by_cases h2 : e = 0 <;> simp [h2]
  by_cases h3 : sentinel ≤ e <;> simp [h3]

-- Theorem 2: cb_safety_code (fn_1) enforces frozen (72), invalid/drift (71), entropy floor (72).
theorem cb_safety_code_exact (st : State) (frozen valid_e drift_u6 ent_m min_ent : UInt64) :
    (fn_1 16 st frozen valid_e drift_u6 ent_m min_ent).1 = st ∧
    (fn_1 16 st frozen valid_e drift_u6 ent_m min_ent).2 =
      if frozen ≠ 0 then 72
      else if valid_e = 0 then 71
      else if drift_u6 ≠ 0 then 71
      else if ent_m < min_ent then 72
      else 0 := by
  simp only [fn_1, fn_1_exec, envSet, b2u, u2b]
  by_cases h1 : frozen = 0 <;> simp [h1]
  by_cases h2 : valid_e = 0 <;> simp [h2]
  by_cases h3 : drift_u6 = 0 <;> simp [h3]
  by_cases h4 : ent_m < min_ent <;> simp [h4]

-- Theorem 3: cb_decide_cand (fn_2) promotes (0) iff cand < last ∧ cand <= anchor, else freezes (72) iff consec+1 >= max_rb else rollback (10).
theorem cb_decide_cand_exact (st : State) (cand last anchor consec max_rb : UInt64) :
    (fn_2 16 st cand last anchor consec max_rb).1 = st ∧
    (fn_2 16 st cand last anchor consec max_rb).2 =
      if cand < last ∧ cand ≤ anchor then 0
      else if consec + 1 ≥ max_rb then 72
      else 10 := by
  simp only [fn_2, fn_2_exec, envSet, b2u, u2b]
  by_cases h1 : cand < last <;> simp [h1]
  · by_cases h2 : cand ≤ anchor <;> simp [h2]
    by_cases h3 : max_rb ≤ consec + 1 <;> simp [h3]
  · by_cases h3 : max_rb ≤ consec + 1 <;> simp [h3]

-- Theorem 4: cb_anchor_code (fn_3) rejects any invalid or anchor-regressing sealed_e with 71.
theorem cb_anchor_code_refuses_regression (st : State) (sealed_e anchor_e sentinel : UInt64)
    (hst : st.trapped = 0) (hreg : anchor_e < sealed_e) :
    (fn_3 24 st sealed_e 0 anchor_e sentinel).2 = 71 := by
  simp only [fn_3, fn_3_exec, fn_0, fn_0_exec, envSet, b2u, u2b]
  by_cases h2 : sealed_e = 0
  · simp [h2, hst]
  · by_cases h3 : sentinel ≤ sealed_e
    · simp [h2, h3, hst]
    · simp [h2, h3, hst, hreg]

-- Theorem 5: cb_promo_ratio (fn_4) never traps on wr = 0 and computes exact (wp * 1000) / wr.
theorem cb_promo_ratio_safe_and_exact (st : State) (wp wr : UInt64) :
    (fn_4 16 st wp wr).1 = st ∧
    (fn_4 16 st wp wr).2 = if wr = 0 then 0 else (wp * UInt64.ofNat 1000) / wr := by
  simp only [fn_4, fn_4_exec, envSet, b2u, u2b, udiv]
  by_cases h : wr = 0 <;> simp [h]

-- Broken-model negative control 1: NaN energy is NEVER accepted by cb_valid_energy.
theorem neg_ctrl_nan_never_valid (st : State) (e sentinel : UInt64) :
    (fn_0 16 st e 1 sentinel).2 ≠ 1 := by
  simp [fn_0, fn_0_exec, envSet, b2u, u2b]

-- Broken-model negative control 2: Non-zero spine drift NEVER passes safety check (must return 71 != 0).
theorem neg_ctrl_drift_never_passes (st : State) (valid_e ent_m min_ent : UInt64) :
    (fn_1 16 st 0 valid_e 1 ent_m min_ent).2 ≠ 0 := by
  simp only [fn_1, fn_1_exec, envSet, b2u, u2b]
  by_cases h : valid_e = 0 <;> simp [h]

-- Broken-model negative control 3: Anchor violation cand > anchor NEVER promotes (0) even if cand < last.
theorem neg_ctrl_anchor_breach_never_promotes (st : State) :
    (fn_2 16 st 95 100 94 0 4).2 ≠ 0 := by
  simp [fn_2, fn_2_exec, envSet, b2u, u2b]

#print axioms omir_identity_bound
#print axioms cb_valid_energy_exact
#print axioms cb_safety_code_exact
#print axioms cb_decide_cand_exact
#print axioms cb_anchor_code_refuses_regression
#print axioms cb_promo_ratio_safe_and_exact
#print axioms neg_ctrl_nan_never_valid
#print axioms neg_ctrl_drift_never_passes
#print axioms neg_ctrl_anchor_breach_never_promotes
end RsiBreakerCoreLifted

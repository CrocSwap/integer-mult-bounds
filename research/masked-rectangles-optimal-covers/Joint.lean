import Std

/- A 19-test binary linear cover for the three unanchored 4-bit
   positions of CrocSwap #8141. No runtime evaluation axioms. -/
namespace Joint

abbrev Letter := BitVec 4
abbrev Row := Letter × Letter × Letter

def tests : List Row := [
  (8,5,15), (1,4,3), (2,6,1), (4,2,4), (12,2,11),
  (10,11,14), (5,10,7), (5,9,13), (11,10,13), (11,9,7),
  (3,1,2), (12,7,4), (15,15,9), (4,7,11), (9,8,12),
  (6,13,5), (7,14,6), (14,3,10), (13,12,8)]

def dot (x a : Letter) : Bool :=
  let z := x &&& a
  z[0] ^^ z[1] ^^ z[2] ^^ z[3]

def passes (d h : Row) : Bool :=
  dot d.1 h.1 && dot d.2.1 h.2.1 && dot d.2.2 h.2.2

def eligible (x : Row) : Bool :=
  x.1 != 0 && x.2.1 != 0 && x.2.2 != 0

theorem size_and_legal : tests.length = 19 ∧ tests.all eligible = true := by decide

set_option maxHeartbeats 8000000 in
theorem all_deltas : ∀ x y z : Fin 16,
    tests.any (passes (BitVec.ofFin x, BitVec.ofFin y, BitVec.ofFin z)) =
    eligible (BitVec.ofFin x, BitVec.ofFin y, BitVec.ofFin z) := by
  decide +kernel

theorem covers (d : Row) : tests.any (passes d) = eligible d :=
  all_deltas d.1.toFin d.2.1.toFin d.2.2.toFin

/-- Sum of first-success indicators, for a scan that is open until a hit. -/
def owned (d : Row) (active : Bool) : List Row → Nat
  | [] => 0
  | h :: hs => (active && passes d h).toNat +
      owned d (active && !(passes d h)) hs

theorem tally (d : Row) (hs : List Row) (active : Bool) :
    owned d active hs = (active && hs.any (passes d)).toNat := by
  induction hs generalizing active with
  | nil => simp [owned]
  | cons h hs ih =>
    rw [owned, ih, List.any_cons]
    cases active <;> cases e : passes d h <;> simp

theorem first_owner (d : Row) : owned d true tests = (eligible d).toNat := by
  simp [tally, covers]

theorem separates (x y h : Letter) :
    dot (x ^^^ y) h = (dot x h != dot y h) := by
  have eq : ∀ a b : Bool, (a != b) = (a ^^ b) := by decide
  simp only [dot, BitVec.getElem_and, BitVec.getElem_xor, Bool.and_xor_distrib_right, eq]
  have interleave : ∀ a b c d e f g i : Bool,
      ((a ^^ b) ^^ (c ^^ d) ^^ (e ^^ f) ^^ (g ^^ i)) =
      ((a ^^ c ^^ e ^^ g) ^^ (b ^^ d ^^ f ^^ i)) := by decide
  apply interleave

theorem ordered_pairs (a b c x y z : Letter) :
    owned (a ^^^ x, b ^^^ y, c ^^^ z) true tests =
    ((a != x) && (b != y) && (c != z)).toNat := by
  have h (x y : Letter) : (x ^^^ y != 0) = (x != y) := by
    apply Bool.eq_iff_iff.mpr
    simp [BitVec.xor_eq_zero_iff]
  rw [first_owner]
  unfold eligible
  rw [h, h, h]

/-- A support with three differing letters can be any of the four triples. -/
def triple (a b c d : Letter) : Nat :=
  if d = 0 then owned (a,b,c) true tests else 0

def weight (a : Letter) := (a != 0).toNat

/-- Equality holds entrywise, scaled by 8. The charged polynomial is
    (2-r)(4-r), and the corrections at distances 1 and 3 are -3 and +1. -/
theorem walsh (a b c d : Letter) :
    let r : Int := ↑(weight a + weight b + weight c + weight d)
    (2-r)*(4-r) - (if r = 1 then 3 else 0) +
      ↑(triple a b c d + triple a b d c + triple a c d b + triple b c d a)
      = if r = 0 then 8 else 0 := by
  have hn (x : Letter) (h : x ≠ 0#4) : (x != 0#4) = true := bne_iff_ne.mpr h
  by_cases ha : a = 0#4 <;> by_cases hb : b = 0#4 <;>
    by_cases hc : c = 0#4 <;> by_cases hd : d = 0#4 <;>
    simp [triple, first_owner, eligible, weight, ha, hb, hc, hd, hn] <;> decide

#print axioms size_and_legal
#print axioms covers
#print axioms separates
#print axioms ordered_pairs
#print axioms walsh
end Joint

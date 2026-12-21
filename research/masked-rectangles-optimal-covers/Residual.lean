import Std

namespace Residual

/-- Off a minimum response the two members of a query coset agree.
    On that response their weights are complementary. -/
theorem puncture (m a b w : Nat) (split : a + b = m)
    (left : m ≤ a + w) (right : m ≤ b + w) :
    (m + 1) / 2 ≤ w := by omega

/-- Griesmer arithmetic after three successive punctures. -/
theorem tight (a b c d : Nat) (budget : a + b + c + d ≤ 18)
    (base : 8 ≤ a) (ab : (a+1)/2 ≤ b) (bc : (b+1)/2 ≤ c)
    (cd : (c+1)/2 ≤ d) : a = 8 := by omega

/-- The eight-row projection. For a column h, its multiplicity mult
    satisfies 4*mult = excess on queries hitting h. -/
theorem multiplicity (mult hit miss : Nat)
    (total : hit + miss = 4) (incidence : 4*mult = hit) :
    (mult = 0 ∧ hit = 0) ∨ (mult = 1 ∧ miss = 0) := by omega

/-- Count the ten remaining A forms by their three low bits 1,...,7.
    If a particular outside row had a high B or C bit, normalize its
    A form to 1. Queries 1,3,5,7 would then need six outside hits.
    All other queries need five. These are the seven dot-product sums. -/
theorem noHigh (a b c d e f g : Nat)
    (budget : a+b+c+d+e+f+g ≤ 10)
    (q1 : 6 ≤ a+c+e+g) (q2 : 5 ≤ b+c+f+g)
    (q3 : 6 ≤ a+b+e+f) (q4 : 5 ≤ d+e+f+g)
    (q5 : 6 ≤ a+c+d+f) (q6 : 5 ≤ b+c+d+e)
    (q7 : 6 ≤ a+b+d+g) : False := by
  omega

#print axioms puncture
#print axioms tight
#print axioms multiplicity
#print axioms noHigh
end Residual

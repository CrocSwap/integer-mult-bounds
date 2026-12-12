# A simultaneous charge for two deletion tests

## Policy

Use the scalar word of PR6453 retained in the
[PR6541 inputs](../p104-monotone-frame-ceiling/input/WORD.json.gz).
The rule below concerns **original** scalar supports. It gives an upper
bound on the benefit in this rule even if an implementation could collect
every allowed saving together. It is not a necessity theorem for arbitrary
program rewrites.

Select any subset D of the 770 public input labels for direct replacement.
Write H(r)=r^(1−κ). For each live pair a,b=a+112 the scalar output rows
are a and a+b. Removing a costs H(8)+1. Removing b costs H(8). Thus the
pair costs 2H(8)+1, but its two inputs need not be removed together.
Removing a helper costs H of the dimension change from its initial to
its final frame. These are the direct tariffs under test. No claim that
every implementation must use those tariffs is needed.

Read the scalar word with each MOVE acting as identity. For every such
event e let X_e be the input support of its field just before the event.
Let Y_e contain the public output rows that respond to a perturbation
of that field just after the event. Expand each responding second output
b into both required inputs a,b. All other rows use their own input.
The expanded set is denoted Y_e below. Let O_e be the singleton public
field of the MOVE or the empty set for a temporary field.

Grant the saving H(r_e) if **either** of these holds:

    X_e union O_e is contained in D,
    Y_e union O_e is contained in D.

Here r_e is the dimension difference of the nested frames of the MOVE.
The first test permits removal of an original scalar zero after dropping
inputs. The second permits removal if all responding output rows are
replaced completely. The owner is required in both branches. Grant
every eligible saving once, ignoring interactions, costs of other
operations and all implementation obligations.

**Result.** For every subset and every real κ in [0.003,0.004], granted
savings are at most the direct charges. The empty choice attains equality.
Each selected label outside the 41 public single-MOVE fields leaves at
least 23 millionths of strict deficit. This includes the split-input
problem at 0.0034.

## Certificate

The checker propagates unit rows forward with rational ADD and SCALE.
For the reverse pass, transpose the scalar operation at each step. At
a forward ADD into d from s with multiplier c, add c times the response
of d into that of s in reverse. INIT and CLEAR cut both dependencies.
A unit perturbation after a MOVE has exactly the response stored at that
point. Both passes check the full public boundary. Frame ranks are computed
over the binary field, separately from the rational scalar supports.

For each of 41 labels with one MOVE, its own MOVE has exactly its
replacement tariff. Its owner condition pays for it. Drop those events
and remove the 41 labels from both requirements of all other events.
This makes eligibility easier. If one set implies the other, use only
the smaller required set. Add the common owner to both. Group equal
ordered pairs of sets and equal ranks, using first occurrence order.
This gives 3,230 classes. A class with multiplicity n and requirements
X,Y can save at most n H(r).

At each endpoint of the interval the [table](cover.tsv) assigns
nonnegative weights w_ji in millionths to class j and input i. The
verifier checks both inequalities for every class:

    sum over i in X of w_ji ≥ n H(r),
    sum over i in Y of w_ji ≥ n H(r).

It also checks the sum over j for each available i against its own
replacement price. The sum leaves at least 29 millionths unused.
All table units are divided by one million in these inequalities.

If a class can be collected, one of its two sets lies entirely in D.
Thus the weights on D in that row pay for the whole class. Sum over
collected classes and then over the selected inputs. The column bounds
give the result. A weight on a label common to both requirements does
double duty in the two tests, but is charged only once. The argument
never adds fractional eligibility for two alternative deletions.

## Between endpoints

Interpolate all weights linearly. For a fixed positive integer r the
function H is convex in κ with second derivative H(r) log² r. Thus
the interpolated coverage dominates each class saving. On the cost
side the ranks are at most nine and the extra constant one has zero
curvature. The chord exceeds the true cost by at most

    9 (9/4)² (0.001)² / 8 < 0.000006.

Indeed log 9 < 9/4 by the exponential series through degree five
and its positive tail (degree six also suffices). The interpolation
error is at most the second derivative bound times the product of
the distances to both endpoints divided by two, by comparison with a
quadratic of that curvature. The 29 millionths of unused capacity
therefore leave at least 23 millionths at every point. The single-MOVE
ties are kept exact without interpolation.

The [retained engine](../p104-monotone-frame-ceiling/exact.py) bounds
rank powers by integer series with outward rounding. It uses the log
series after binary scaling with a geometric remainder, then the
exponential series with twice the next upper term for arguments at
most one. The verifier rounds costs down and savings up again to
millionths. No numerical optimizer output is trusted.

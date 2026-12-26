# How many bits of the past decide the future?

This appendix separates a mathematical information limit from an efficient circuit. It supplies the two implications behind the state characterization and a constructive count for the actual radio masks. [The hardware proof](PROOF.md) needs only the easier direction. None of the RTL instantiates a lookup table containing the decision functions.

## The observation model

Consider the exact ordered minimum of unsigned mask sums after the signed transformation in the main proof. The deterministic machine sees complete, descending bit planes exactly once. At a cut after t accepted planes it knows t. It can retain an arbitrary fixed-width encoding of the prefix, but has no other input-dependent history, feedback from the source, rereads, time channel or early partial output. It may already have emitted a forced index. External input storage, protocol state, elapsed cycles and code size are outside this information measure. The worst cut of the 16 × 32 × 12 problem needs **exactly 44 bits** in this model. A circuit implementing the encoding can be prohibitively expensive.

Let D = 2^(B−t), let P_i be the integer prefix cost and A_i the active positive set. A remaining suffix is a vector u from the integer box [0,D−1]^n. Its cost for row i is

    C_i(u) = D P_i + sum(u_k for k in A_i).

Write f_P(u) for the smallest minimizing row. Rows have equal weight and h_ij = |A_i ∖ A_j| = |A_j ∖ A_i|. A row is possible if it occurs in the image of f_P. Possibility is a property of the prefix alone.

## Theorem A. The exact signature

At fixed depth, two prefixes induce identical answers for every remaining suffix if and only if they have the same possible rows and the same relative prefix costs on these rows. In particular one may store the following signature.

    For each i, record ⊥ if impossible, else P_i − min P.

The all-zero suffix chooses a minimum prefix cost, so the minimum used in this expression is attained by a possible row. If the signatures match, every outcome is identical, since all possible full costs change by one common constant.

For necessity, the common output map gives the same set of possible rows. Connect two suffixes by an edge if they differ by a unit in exactly one coordinate. This finite graph is connected. On each edge, any pairwise cost difference changes by at most one. Suppose the winner changes from i at u to j at v. If i has priority, C_i−C_j is at most zero at u and at least one at v. It must take the values 0 and 1. If j has priority, the two values must be −1 and 0. This fixes D(P_i−P_j) because the suffix contribution at u is known. It fixes the same value for every prefix with this output map. Projecting paths in the connected graph to winner labels connects all possible rows. Summing differences on these paths fixes all relative prefix costs. A singleton image has a single normalized value zero and needs no path argument.

Equality of suffix functions persists under restriction to the next plane. The signature therefore defines a valid deterministic state with a well-defined next-state function. Different nonconstant functions cannot share state at the same depth, since one suffix distinguishes them. This is the usual residual-function principle for ordered decision diagrams. The additional content here is the explicit arithmetic description of each class.

**Scope of the edge argument.** It also works for integer affine offsets that are multiples of D whenever each pairwise slope change on a unit edge has magnitude at most D. A winner crossing restricts the unknown offset difference to at most D consecutive integers, containing at most one multiple of D. Larger slopes can fail. With two costs 0 and kD−(D+1)u on 0 ≤ u < D, D ≥ 2, the first row has priority. Both k=0 and k=1 select row 0 only at u=0, and row 1 everywhere else. Their relative offsets differ. The radio proof uses only the unit case. The count does not cover arbitrary access order or other output types.

## Theorem B. Which rows are possible?

To favor j simultaneously against all rivals set u=0 on A_j and D−1 elsewhere. Each C_i−C_j takes its maximum. Consequently j is possible exactly when

    D(P_i−P_j) + h_ij(D−1) ≥ [i < j]  for every i ≠ j.

The opposite corner tests whether j is forced. If two rows are possible then |P_i−P_j| < h_ij. At D>H = max h, this strict bound for a set of rows ensures none of them dominates another at its favorable corner. A distinct row that trails the minimum by at least H is impossible because its best improvement against that minimum is too small.

## The radio case. A finite counting argument

Use indices 0 through 7 in the first half and 8 through 15 in the second. In the actual [mask table](../specs/radio.json), every column has four ones in each half. For any chip the two coefficients in positions i and i+8 have the same exclusive-or for every i. Thus the **complete** gap vector g = P − min P satisfies

1. The two half sums are equal and divisible by four.
2. For all eight pairs (i,i+8), the difference between their entries has the same parity δ.

The first statement follows by summing the columns and then subtracting eight times the common minimum. The second follows by reducing the pair differences modulo two. The checker confirms both identities directly from the masks.

### An upper count for every depth

Enumerate for each δ the 16-entry words whose entries are absent or integers in [0,9], with minimum present entry zero. Every pair of present entries must differ by strictly less than its h. Each completely present (i,i+8) must satisfy δ. If a half is complete its sum must be divisible by four. If no pair is wholly absent, every absent entry has a parity fixed by its partner. Reject odd implied sums. Both halves have the same implied parity since there are eight pairs. A wholly absent pair can adjust the parity of both halves. These tests are necessary. We ignore any remaining constraints for the upper count. A word with no complete pair may be counted in both parity cases, which is harmless for this direction.

There are **11,454,472,328,695** accepted words counted with this multiplicity. Thus at most 44 bits suffice. This is a bound on classes, with a different code permitted for each known depth. The abstract next-state table can be defined by choosing a representative of every class and appending the next plane.

### A constructive lower count at depth eight

Keep the same tests and require at least one absent entry in each half, and at least one completely present pair. The latter condition fixes δ uniquely and ensures that the function still requires a decision. There are **9,741,356,627,918** such words. Each can actually be realized at t=8, with D=16, by the following construction.

* Fill absent entries with 10 or 11 according to the required parity. For a wholly absent pair, either orientation consistent with δ is allowed. If the two half sums are odd, flip both parities of one such pair. The upper tests ensure there is one in this case. The sums are now even and at most 88.
* Set S to the smallest multiple of four at least as large as both sums. It is at most 88. In each half raise one originally absent entry by the nonnegative even difference to S. All pair parities are unchanged. The originally absent rows have gap at least 10, so a present zero row defeats them on every completion. The remaining pair differences satisfy the strict bounds. At the favorable corner for each present row, its minimum advantage over a different present row is at least D−h ≥ 6. Thus the present rows are exactly the possible rows.
* Realize the filled g using actual eight-bit input prefixes. Let A be the 16 by 32 binary mask matrix and R its row differences A_i−A_0. Invert the submatrix at rows 1 through 14 and columns 0 through 13 over the rationals. Multiply the inverse by the vector of g_i−g_0 for i=1,...,14. Call the resulting length-14 vector b. Add b to the first 14 coordinates of a length-32 constant vector of 128s. The other coordinates remain 128.

Here is a short check of the last step, including integrality. Write u and v for the two halves of g. Every allowable completed vector can be written with integer free parameters u_0,...,u_6, m, δ, l_0,...,l_6 as

    u_7 = 4m − sum(u_0,...,u_6)
    l_7 = −4δ − sum(l_0,...,l_6)
    v_i = u_i + δ + 2l_i.

The common sum is 4m. In [states.py](states.py), the 16 unit choices for these parameters all give integral b and satisfy R(b,0,...,0) = g−g_0 in **all 16 rows**. The map is linear, so the identities hold for any integer choices. For every row of the matrix taking g to b, the sum of the two half maxima is at most 1 and the sum of the two half minima is at least −1. The entries of g are nonnegative with half sums S. Hence |b_i| ≤ S ≤ 88. Every resulting chip prefix lies between 40 and 216, inside the legal unsigned range. R annihilates the constant vector. The normalized differences therefore equal g precisely. The original signed coding is bijective, so these are legal input prefixes.

The lower count exceeds 2^43 and the upper count is less than 2^44. Rounding the two bounds gives the same worst-cut width. Neither count is being asserted to equal the exact number of classes. The count says nothing about the area or delay of the logic driving 44 physical registers. Even ignoring control, the original four-bit-per-lane design uses 64 data bits and the retimed raw vector uses 96.

## Auditing the counts

[The C++ counter](state_count.cpp) fixes the first row at zero, assigns pairs in index order and narrows the remaining intervals whenever it fixes a present value. The summary also records each half's residue or incompleteness, whether the implied parity is odd, even or flexible, whether any complete pair has appeared and the zero multiplicity z. An empty label is never pruned by an interval. States with equal summaries have identical legal continuations, so their multiplicities add. The number of possible assignments per parity is at most 11^16, inside 64 bits. The distance matrix is invariant under simultaneous cyclic shifts of the halves and under exchange of halves. These permutations are transitive and preserve every counting condition. A pattern with z zeros appears z times when one sums over all 16 possible choices of anchored row. Thus weight the counts with row 0 fixed by 16/z using rational arithmetic. The count uses no assumption of a free group action.

[The second counter](recount.py) never anchors a row or uses the symmetry. A label is an ordered pair of gaps or absences. For each possible next label, the [C++17 evaluator](compatibility.cpp) intersects every future alphabet with the compatible labels from that pair. A list of remaining alphabets determines all the remaining choices. It memoizes a histogram of terminal conditions for that list. Each histogram entry records both half residues and two flags for a present zero and a complete pair. In a complete half, store the sum modulo four. In an incomplete half store the implied parity, or mark the parity free when a whole pair is absent. Processing the chosen labels in reverse order gives the same residue because addition, reduction modulo two and the two presence flags are order independent. The unconstrained-parity state is absorbing. At most 80 labels to the eighth power fit in an unsigned 64-bit count. The implementation uses a 128-bit mask type available in the tested Clang and GCC toolchains.

The driver checks the evaluator against a separate forward Python recursion on a smaller alphabet, including all possible absence patterns. Both parity branches agree. It then evaluates all labels through 9. The first count and this calculation have different state keys, symmetry handling and residue implementations. They share the mathematical counting conditions, so agreement cannot establish those conditions by itself.

Run `python3 proof/states.py` and `python3 proof/recount.py`. Their per-parity counts should agree. [The construction record](../results/states.json) contains the full projected matrix multiplied by four, the histogram by zero multiplicity, two concrete prefixes, sampled checks and an exhaustive check on [the small bank](../specs/tiny.json). In that check, the arrays of signed answers for every possible remaining suffix partition all prefixes exactly the same way as the computed signatures. [The recount](../results/recount.json) is a second executable calculation. The theorem uses finite enumeration, exact rational algebra and a written argument. The counters and the combinatorial reasoning are part of the trusted base.

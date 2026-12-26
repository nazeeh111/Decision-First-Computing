# What the hardware must decide

A specification is an ordered list of distinct binary masks of equal weight. A 1 in column j stands for +1, a 0 for -1. Input x consists of n independently arbitrary signed two's-complement B-bit integers. The only requested result is the least row index maximizing the exact signed bipolar dot product. There is no rounding, saturation or arithmetic wrap in this definition. Signed B+ceil(log2 n)+1 bits always suffice for direct evaluation. No accuracy assertion refers to a transmitted label. The hardware is a digital decision block.

## Contract

* Assert synchronous active-high reset for at least one rising edge before use. Reset aborts any unfinished transaction. Ignore the result register when done is low. There is no output backpressure.
* With reset low, a rising edge with valid and ready consumes word. Word bit j is column j of the plane requested by addr. Plane 0 is the sign plane, then the remaining planes arrive in descending significance. Data must belong to the same vector until its decision. At a stall a valid source may retain a word. The variable-length interface uses ready low on its retirement cycle to cancel the unused suffix. Advance to the next vector when done is observed. No unaccepted word carries across a cancellation.
* The fixed reference is free-running. It accepts the start of the next query as it retires the preceding one. A producer for this mode advances after B accepted planes. Its addr rolls over to 0. A variable design and the fixed reference are compared by transaction order, never by requiring simultaneous pulses.
* A response is registered one edge after the last accepted plane in the verified cores. A pending plane is processed even if valid subsequently goes low. No fairness is needed for safety. Progress requires supplying the requested planes. Under continuous supply the variable core uses P+1 issue slots per decision with 1 ≤ P ≤ B. The reference uses B issue slots in steady state. A separately benchmarked pipelined reference delays output further.

## Proof by composition

Write M_i for the positive columns of row i. Remove their common intersection and call the remaining sets A_i. Let W be their common size and H be the maximum of |A_i minus A_j| over ordered pairs. Complements and set differences below are relative to the given columns.

**1. Change of objective.** Put y_j = 2^(B-1)-1-x_j, so y is unsigned. The leading bit of y is the sign of x. Its other bits are the complements of the lower bits of x. The bipolar score is twice the sum over M_i, minus the sum over all columns. The latter and the intersection terms are common. Maximizing this score with stable ties is exactly minimizing C_i = sum over A_i of y_j, with the same ties. The maximum cost W(2^B-1) fits the compiled reference width. All P_i start at zero. Each accepted digit updates P_i to 2P_i+c_i, where c_i is the number of ones of the y plane in A_i. P_i is the sum of the observed unsigned prefixes. If r planes remain, C_i = 2^r P_i + T_i with T_i the sum of r-bit suffixes on A_i.

**2. Exclusion.** Shared coordinates cancel. For any i,j the smallest possible C_i-C_j is

    2^r (P_i-P_j) - |A_j minus A_i| (2^r-1).

It is attained by setting the unseen suffixes in A_j minus A_i to their maximum and those in A_i minus A_j to zero. In particular any gap P_i-P_j ≥ H gives a strictly positive cost difference, including when r=0. This witness eliminates i irrespective of the future fate of j. For each prefix the first minimum of P is the winner for the all-zero y suffix. Checking the displayed lower bound against every competitor with a unit penalty for an earlier competitor is necessary and sufficient for a determined winner. Necessity needs one violating completion per failed test. It does not require that all extrema occur simultaneously.

**3. Folded state.** Let Q be the bucket size and L=H+Q-1. Live registers g are nonnegative integers less than L. All ones at width bit_length(L) is a distinct dead marker. At the start of every plane there is an integer O such that every live lane satisfies P_i=O+g_i, at least one g_i is less than Q, and the true final winner is live. At reset all registers and O are zero. The actual circuit never represents O.

For each live lane form z_i=2g_i+c_i. Choose F=Q floor(min_live z/Q). Because of the low live lane the minimum is at most 2(Q-1)+W. Only buckets through that value are instantiated. The last bucket is an implicit default. For each live lane subtract F. If z_i-F ≥ L mark it dead. A witness j in the lowest occupied bucket has z_j ≤ F+Q-1, hence z_i-z_j ≥ H. This is a true prefix difference, so i cannot win by step 2. Existing dead lanes stay dead. Every survivor satisfies P'_i=(2O+F)+g'_i and there is again a survivor below Q. No masking of unknown numerical low bits on a live lane occurs. Only the global origin is lost.

If one lane remains, it must be the correct winner. On the last plane the stable minimum of g gives the reference winner. It must be in the bottom bucket. Resolve those lanes by successively retaining the zeros of each remaining high-to-low bit when any exist, then choosing the first remaining index. This implements exact fallback without replaying any earlier plane. The same logic handles Q=1 with no residual bits. An optional first-plane shortcut checks whether the nonnegative varying columns equal A_i. For any competitor of equal weight there is at least one positive-only and one negative-only coordinate. On the sign match each positive-only input is ≥0 and each negative-only input ≤-1. Row i strictly wins. The proof also covers zero and the most negative value.

**4. Control induction.** The controller miter checks an arbitrary pair of consecutive synchronous states with arbitrary incoming state and arbitrary combinational cut outputs. The first edge either resets everything relevant or captures exactly the data handshake and consumes the previously pending digit once. If it retires, it clears the prefix state and produces exactly the specified result. Otherwise it preserves the registers on a bubble or advances by one. Position starts at zero and cannot exceed B-1 because a pending last digit forces retirement. This permits induction for any number of vectors, stalls and reset interruptions. The reference follows the same argument with full P and no early exits. A fixed-width, fully unrolled simulation is unnecessary for the main claim.

## What the machine checks

Run `python3 proof/verify.py fold fixed` from the project directory. The checker reads the two delivered RTL files and the high-level masks independently, without importing the compiler.

| Check | Obligation |
|---|---|
| cut | Yosys elaborates the actual RTL. A checker follows module ports by bit ID. It proves exact linear polynomials for every count by summing coefficients in the unsigned add DAG and rejecting overflow at each node. |
| encode | Universal SAT over the original digit module with a verification-only observation of the counted wires. Checks all n bits and every sign match. |
| translation | Universal SAT with arbitrary legal register tuples and arbitrary costs from 0 through W. Every previous dead stays dead. Each live output represents exact subtraction or meets the discard threshold. At least one low live lane remains. This implication is sufficient even without requiring a particular minimal-base implementation. |
| resolve | Universal SAT over every legal tuple with a low live lane. Checks stable winners by explicit comparison to every index and exact one-survivor detection. |
| accumulator and tournament | SAT checks the full-width recurrence and absence of early exits. The checker reconstructs an ordered binary tree from Yosys unsigned comparisons and multiplexers. Every branch selects the matching value and index, gives equality to the left, and covers exactly the ordered leaves once. The minimum property follows by induction on the tree. |
| controller | The original top with verified children replaced by unconstrained outputs. Universal two-time-step SAT extracts one transition, including communication, output and reset. The proof uses no assumptions of exhaustive traffic or legal digit values for this step. |
| integer | Z3 refutes the negations of the translation, output-order, signed recoding, witness, sign match and finite-suffix inequalities. It checks the reference width for each step and exclusion for every r. |

See the per-design records in `results/proof/`. Generated miters and SMT queries are recreated under `work/proof/`. The proof is a composition of machine checks with the induction above. The checker and solver implementations, the semantics of Yosys for this synthesizable subset and the composition argument are trusted. It is not a proof in a foundational proof assistant, a guarantee for arbitrary edited HDL, or a verification of the Python compiler for future instances. Only named checked instances are covered. The separately simulated mapped gates, comparator baselines, buffer costs, workloads and analog front end are outside the main equivalence claim.

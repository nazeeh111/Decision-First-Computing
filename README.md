# Decision-First Computing

**Synthesizing hardware from the information required to decide**

A 32-chip matched-filter bank normally accumulates 16 correlations. If only the first winning index matters, hardware can discard the common origin, remove candidates that no suffix could rescue and stop when every remaining input would give the same answer.

[Paper and figures](output/pdf/decision-first.pdf) · [Interactive trace](demo/index.html) · [Verified build](synthesize.py) · [Pipelined hardware](examples/throughput/README.md) · [RTL](rtl) · [Generator](src/generate.py) · [Proof](proof/PROOF.md) · [44-bit limit](proof/STATES.md) · [Experiments](REPRODUCE.md) · [Commercial assessment](COMMERCIAL.md)

![A real RTL trace. Three input planes reduce 16 rows to seven and then one.](output/diagrams/trace.png)

## What the prototype establishes

The reference accepts any vector of 32 signed 12-bit samples, compares 16 exact bipolar dot products for the 2.4 GHz IEEE 802.15.4 symbol table and returns the smallest maximizing index. There is no clipping, rounding or wrap in the objective. The all-input argument covers every one of the 2^384 possible vectors, including ties and endpoints. It starts after synchronization and chip extraction. [The proof](proof/PIPELINES.md) combines RTL SAT checks and explicit induction. A generated instance must be checked separately.

The main workload uses 3,500 simulated inputs with noise standard deviation equal to chip amplitude. A checksum-verified packet capture supplied the symbol frequencies. The signed chip values are simulated. The FPGA implementation runs used the iCE40 HX8K-CT256 with two synchronous RAMs in every row, all control, independent clocks, a common 40 MHz sweep request and three placement seeds. These are simulated cycles and internal routed timing estimates. No board was measured.

| Complete system | Packed cells | Median MHz | Useful reads | Capacity M/s | Finite M/s | Fresh M/s | At 30 Mword/s |
|---|---:|---:|---:|---:|---:|---:|---:|
| Deep full evaluation | 1,653 | 140.88 | 12.000 | 11.74 | 11.21 | 5.74 | 2.044 |
| Full-width exact pair | 3,100 | 50.45 | 2.293 | 22.00 | 18.20 | 3.42 | 2.197 |
| Direct minimum | 1,456 | 47.36 | 2.293 | 20.66 | 17.95 | 3.24 | 2.189 |
| Interleaved bucket | 1,296 | 72.87 | 3.022 | 24.12 | 21.50 | 4.73 | 2.237 |
| **Refined, tagged** | 1,636 | 75.26 | 2.293 | 32.82 | 27.14 | 5.09 | 2.288 |
| Refined, in order | 2,428 | 76.45 | 2.293 | 33.34 | 26.06 | 5.12 | 2.278 |

**The advantage depends on the interface.** The refined design processes a sustained workload at an estimated 32.82 million decisions/s versus 11.74 for a deeply pipelined full evaluation. Across the actual second-window completions the rates are 32.60 and 11.74. The two designs use 1,636 and 1,653 packed cells. Against the full-width pair design with the same five contexts and exactly the same reads, refinement raises estimated capacity by 49% while cutting packed cell count by 47%. Mean response latency is similar at 152 and 149 ns. Refined needs independent jobs and emits tagged answers. The in-order version costs 792 more cells. Its timing range overlaps the tagged version.

* **Capacity** divides the median clock by mean reads when all contexts remain occupied. A repeated immutable workload exposes hardware capacity. Real applications should cache duplicate answers.
* **Finite** times 875 complete 16-page runs through the last response with data already resident. **Fresh** adds 192 input writes per batch at each design's own clock. The last column caps both suppliers at the same 30 million words/s using write schedules tested in RTL. Every column uses millions of decisions per second. Charging for input can reverse the ranking.
* **Strong controls** include full-width early termination, an exact minimum circuit, the same reads with two-stage normalization, a more conservative bucket and a deeply pipelined full calculation. Replacing the first pipeline with the deeper one changed the isolated comparison from 5.38 to 11.64 M/s, ahead of the original 9.75 M/s bucket. See [bare cores](results/area_timing.csv), [complete systems](results/systems.csv), [finite latencies](results/latency.csv) and [bandwidth limits](results/bandwidth.csv).
* **Switching** in the refined system decreased by 78.3% at settled FPGA sink pins per fixed resident work volume relative to the deep pipeline. A separate 1.10 V calculation yields 7.59 versus 39.77 pJ of modeled standard-cell pin charging. Direct minimum gives 7.16 pJ, ordered refinement 9.28 pJ. The calculation omits memory internals, glitches, placed wires, cell-internal energy, clock distribution and leakage. It cannot establish physical power or total energy savings.
* **Where it loses** includes batches reloaded at the full local clock, a serial chip stream that requires a transpose, the short image classifier and adversarial all-tie streams. The ordered version can need 62 enabled edges from admission, versus 21 for the deep reference. [Stress tests](results/schedules.json) reached that limit.

![One read port serves five contexts.](output/diagrams/contexts.png)

## Try it

Open [demo/index.html](demo/index.html) locally. No server or dependencies are required. Choose **Shared offset** and compare **Buckets of four** with **Compact pair** or **Common prefix**. The first reads all twelve planes. The others can certify the same answer after two. Step back and ask for a different suffix. The model distinguishes rows kept by hardware from rows that could still win. The full score is evaluated separately for teaching.

With Python 3.10 or later and a C++17 compiler, these commands validate the supplied records and replay the mapped networks. The full solver and synthesis suites are optional for this first inspection.

```sh
python3 reproduce.py check
python3 tests/evidence.py
python3 tests/bus.py
python3 tests/replay.py fast boundpair pipe
python3 bench/system_pins.py replay refined deep
```

With [OSS CAD Suite](https://github.com/YosysHQ/oss-cad-suite-build) installed on PATH or selected by `OSS_CAD_SUITE`, run the Icarus trace, generate a new file and reproduce the principal proofs.

```sh
python3 reproduce.py example
python3 synthesize.py specs/radio.json --map
python3 src/generate.py specs/radio.json --mode fast -o work/example.v
python3 src/generate.py specs/radio.json --mode boundpair -o work/example_pair.v
python3 proof/verify.py fold fixed q1
python3 proof/retime.py fast
python3 proof/retime.py rtmin
python3 proof/bounded.py
python3 proof/pipeline.py
```

The single-command build puts two checked original-placement implementations, solver inputs, records, optional iCE40 mappings and a final verification receipt together under a new folder in `work/verified`. It publishes a receipt only after every requested step succeeds.

Other proof and synthesis commands refresh their corresponding result records. For a clean comparison, keep the distributed archive intact and use a separate extracted copy. [Reproduction notes](REPRODUCE.md) give the exact stage order, dependencies, costs and boundaries.

For the strongest radio designs the architecture generator is specialized to the selected codebook. Use `python3 src/contexts.py` for the five interleaved variants. [Build and connect these systems](examples/throughput/README.md) for exact invocation and interface details.

## The main ideas

1. **Compare differences before bounding them.** Cost coding is a sign wire and lower-bit inversions. Delete common columns. For every candidate pair the worst unfinished cost difference depends only on the exclusive positions.
2. **Separate accuracy of the decision from accuracy of its origin.** Let the live relative costs be g. Form z = 2g + digit count. Find the lowest occupied interval [F,F+Q−1]. Subtract its lower end exactly. Its upper end proves each discard at translated value H+Q−1 or larger, where H is the greatest one-sided difference between masks. Every retained comparison is exact. The fallback is ordinary priority on the last plane, without replay.
3. **Compile the earliest possible stop.** With Q=1 a live gap is zero. Every unfinished pair threshold is positive. If all other gaps clear the thresholds for a proposed leader, that leader must be the zero. Shared predicates avoid selecting a leader before testing rivals. For these masks, 240 ordered tests reduce to 104 distinct schedules before mapping.
4. **Identify the information that cannot disappear.** At fixed depth two prefixes are interchangeable exactly when they have the same possible winners and relative costs on those winners. Unit changes in the suffix expose the exact pairwise margin at every change of winner. [The state proof](proof/STATES.md) bounds the worst number of distinguishable futures between 9,741,356,627,918 and 11,454,472,328,695, which fixes the width at **44 bits** with known depth and unrestricted logic. Actual circuits retain 64 translated or 96 raw lane bits to make the update inexpensive.

5. **Refine a shared origin in stages.** Suppose q divides Q. Normalize and remove at Q, then repeat at q. The surviving gaps and absence markers equal those from direct normalization at q. The first step cannot delete a fine survivor. With Q=4 and q=1 the second minimum only needs to distinguish four possible values. The refined bank passes five independent queries through this path to keep the read port occupied. [Proof and counterexamples](proof/PIPELINES.md)

![The retimed bucket architecture](output/diagrams/architecture.png)

## A direct implementation of the information limit

[The small state-machine study](examples/minimal/README.md) turns the exact signature into a ROM. Six decision bits are both necessary and sufficient for that bank. All 262,144 complete RTL transactions passed at the earliest safe depth, as did the mapped tests covering 3,712 reachable transitions. It uses 23 logic cells and six memory blocks. Full arithmetic uses 109 cells and zero memory blocks. These three additional placements are separate from the main tables.

[The larger-bank analysis](results/possibility.csv) also measures the difference between possible and retained candidates. After two planes, only 27.1% of the main queries still have an undecided winner, while bucket hardware requests a third plane on 87.9%. This gives up reads in exchange for simpler logic.

## Use the hardware

Compile **one engine at a time**. For the five tagged designs follow the [synchronous interface](examples/throughput/README.md). The following instructions apply to the original single-query cores. For their memory systems, add either [resident.v](rtl/resident.v) or [demand.v](rtl/demand.v) as the top `resident`. Set `FIXED=1` for the continuous pipeline or deep reference with the read-ahead source. Use `FIXED=0` for the adaptive engines. The standalone chip-stream experiments have different port widths.

Assert active-high synchronous reset before use. Drive `word[j]` with the bit of sample j specified by `addr`, starting with the sign bit at address zero. A rising edge with `valid && ready` accepts the word. For the variable engines, `ready` goes low for retirement. Cancel the unused suffix and advance on `done`. Fixed designs can accept the next vector on retirement. Sample `winner` only when `done` is high. Reset cancels partial work. There is no result backpressure. [The full interface and proof](proof/PROOF.md) cover stalls and tie rules.

## Evidence and scope

| Question | Evidence |
|---|---|
| Which work predates this? | [Novelty audit](audit/novelty.md) and [142-query discovery log](audit/search.json) and [targeted follow-up](audit/follow-up.json). High-bit trellis normalization and interleaving have precedents. No priority or patent claim. |
| What exactly is verified? | [Main proof](proof/PROOF.md), [extensions and mapped equivalence](proof/EXTENSIONS.md), [canonical states](proof/STATES.md), [pipelined proof](proof/PIPELINES.md), [per-instance records](results/proof), [review dispositions](reviews/dispositions.md) |
| What was measured? | [Area and timing](results/area_timing.csv), [341 workload records](results/performance.csv), [six initial sources](results/resident.csv), [six follow-up systems](results/systems.csv), [supplier sensitivity](results/supply.csv), [gate activity](results/activity), [input provenance](data/README.md) |
| How can the results be checked? | [Rebuild and replay guide](REPRODUCE.md), [worked cycle trace](results/worked.csv), [VCD](results/decision.vcd), [implementation archive](output/implementation-evidence.zip) |
| Where is the editable report? | [LaTeX](paper/main.tex), [state theory](paper/state.tex), [memory study](paper/source.tex), [deeper pipelines](paper/parallel.tex), [write-rate analysis](paper/supply.tex), [figure generator](paper/figures.py), [table generator](paper/tables.py) |

The hardware proofs apply to specific emitted instances, with an explicit mathematical composition argument. The compiler itself and post-route electrical implementation are outside the claim. Additional instances must be checked separately. The real digit-image experiment uses a fixed binary classifier. Correctness means reproducing its answers, even when the classifier gets a label wrong.

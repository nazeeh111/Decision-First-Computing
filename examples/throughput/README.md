# Complete decision pipelines

The fastest single-query core in the main bit-plane experiment has a dependent path on every plane. This follow-up retimes both full accumulation and adaptive execution. All systems include a synchronous store with 16 pages, counters, reset, final selection and output registers. The FPGA source, controller and engine are placed together. Both RAM blocks and all control count towards cost. [The argument](../../proof/PIPELINES.md) explains each universal RTL check and its limits.

| Module source | Plane policy | Number of contexts | Output protocol |
|---|---|---:|---|
| [Deep pipeline](../../rtl/deep.v) with [source](../../rtl/resident.v) | All twelve, one per clock | Continuous | In order |
| [Full-width pair](../../rtl/wide.v) | Earliest forced decision, full-width feedback | 5 | Tagged |
| [Direct minimum](../../rtl/normalized.v) | Earliest forced decision, exact minimum in one stage | 4 | Tagged |
| [Bucket](../../rtl/interleaved.v) | Coarse elimination and perfect sign match | 4 | Tagged |
| [Refined](../../rtl/refined.v) | Earliest forced decision, two nested translations | 5 | Tagged |
| [In order](../../rtl/ordered.v) | Same refined decision, plus a 64-entry response buffer | 5 | In order, with ID |

## Ports and initialization

Use a single design at a time. The last five files define their own top module named `resident`, including the memory. For the first row compile both named files and set `FIXED=1` on `resident`. They use the same ordered masks and signed reference.

* On successive rising edges with `rst=1` and `wr=1`, load 192 words. Each 8-bit write address is `16 * page + plane`. There are 16 pages. Plane zero holds all 32 sign bits. Word bit j holds the bit of input j at position 11 minus the plane number. Skip addresses with low nibbles 12 to 15. A bubble during loading has `wr=0`. RAM contents outside loaded addresses are irrelevant.
* For the tagged interface, fix `looping` at 0 to start a single batch, or 1 to measure repeated service of the same pages. Set `step=1` for normal operation. During processing, release reset, leave `wr=0` and take results on every rising edge with a registered `done=1`. Consecutive pulses can occur. A low step pauses processing and suppresses that edge's output pulse. It cannot retract an answer already returned.
* The six-bit `tag` is the absolute request number modulo 64. Its low nibble gives the read page. A direct consumer can scatter by tag. Use the ordered implementation if answers must be sequential. Once all 16 answers have arrived, hold reset to reload. Load and execution do not overlap.
* The deep pipeline has no step, mode or tag ports. It reads continuously in page order until reset. In the fresh-batch experiment, reset begins after the sixteenth response. The nine reads of the next lap before that reset are charged to the batch.

## Reading the tables

In [systems.csv](../../results/systems.csv), `compute_Mquery_s` divides the median routed internal clock estimate by mean useful reads. Every context in the repeated job stream issues one word on every visit. An empty slot is refilled immediately. For a long stream the total work is the sum of the required prefix lengths plus bounded work in progress. With immutable pages this is a **capacity** result. Real demand for exactly repeated queries should cache answers.

The active window in [the mapped simulations](../../results/resident) contains the read volume for 14,000 independent presentations of the main samples, after an equally long warmup. An interleaved loop may return more or fewer than 14,000 answers within that window because its endpoints can have different pending jobs. `measured_window_Mquery_s` uses the actual completions. Steady switching and pin columns are normalized by that fixed work volume. The finite columns avoid this boundary effect. All 875 fresh 16-page groups start empty and drain every answer. `finite_Mquery_s` excludes the input writes. `loaded_Mquery_s` adds 192 writes per batch at each circuit's clock. `at_30_Mquery_s` uses an absolute cap of 30 million 32-bit words/s and an integer write cadence checked in Icarus. The [bandwidth sweep](../../results/bandwidth.csv) gives the other operating points.

[Latency](../../results/latency.csv) counts admission through response, including both endpoints and any ordering delay. It excludes time waiting to be admitted and external stalls. `displaced_returns` counts responses at different ordinal positions, including displaced earlier responses. `unordered_batches` counts whole batches affected. The raw sample sets are repeated only enough to make whole 16-page batches for that group. This grouping adds no new independent observations. FPGA sink events are settled pre-edge logic changes with fanout, including RAM pins. The [pin model](../../bench/system_pins.py) separately maps the memory-cut logic to Nangate45. It retains the address logic, control and any order buffer. A checked read trace supplies the registered memory bus. No RAM-internal energy, routing, cell-internal power, leakage, glitches or board power is inferred.

## Reproduction

Run from the distribution root with Python assertions enabled. The first group checks existing evidence and requires no CAD software. The optional C++17 replays simulate the two bare full-precision circuits mapped from the deep pipeline, then the six controllers with the synchronous memory data supplied externally.

```sh
python3 bench/scaling.py --verify
python3 tests/schedules.py --verify
python3 examples/throughput/study.py replay
python3 bench/system_pins.py replay
```

The [rebuild guide](../../REPRODUCE.md) specifies the CAD and library prerequisites. To regenerate the added study after the original checked instances, run `python3 reproduce.py throughput`. It writes the results from scratch or verifies cached netlists and routes. The following commands rebuild just the ordered design, test queue pressure and replay an actual mapped RAM system. They require the original proof records and the supplied radio cases. Use a working copy to preserve the original evidence.

```sh
python3 src/contexts.py
python3 proof/contexts.py refined
python3 proof/order.py
python3 tests/schedules.py
python3 examples/throughput/place.py ordered
python3 bench/visits.py ordered
python3 bench/visits.py --limited ordered
python3 bench/tagged_activity.py ordered
```

The [parallel single-query variant](../../rtl/parallel.v) is a separate engineering experiment. It tests lanes against simultaneous bucket witnesses and shares the counts used by the final pipelines. It has a checked update and three FPGA placements. Its stronger fanout and many carry cells made it an unattractive area trade. The original single-query family and the six complete throughput systems retain separate tables.

# Commercial assessment

**Pilot the design in a system that already has many independent index-only decisions in bit-plane memory. Defer a standalone 802.15.4 product.** The most defensible offering is a generator and per-instance correctness check, plus integration evidence on the buyer's traces.

The [CC2420 modulation description](https://www.ti.com/lit/ds/symlink/cc2420.pdf#page=24) gives 32 chips per four-bit symbol at 2 Mchip/s. That is 62,500 decisions per second. Even our direct chip-stream implementation has substantial capacity for one such stream. The value proposition for a single channel would need a demonstrated energy or resource saving at the actual duty cycle.

## Deployment choice

| Customer condition | First design to test | Evidence and qualification |
|---|---|---|
| Many independent, resident jobs and a consumer accepting IDs | Five-context refinement | Estimated 32.82 million decisions/s in the limit, 32.60 over the observed window. The deeper full-score pipeline reaches 11.74. Both occupy about 1,640 packed cells and two RAMs. |
| Concurrent work, strict output order | Refinement plus the response buffer | Adding order costs 792 cells and allows a worst response time of 62 enabled edges. The two adaptive timing ranges overlap. Verify actual percentile deadlines. |
| Tight logic budget | Interleaved bucket | 1,296 cells, 24.12 million/s resident. Reads more planes than exact refinement. |
| Exact answers but frequent ties, limited concurrency or hard deadlines | Deep full-score pipeline | Constant 12 reads and 21 edges to response with memory. At median clocks it is also faster on average for individual response latency, about 149 ns versus 152 ns for tagged refinement. |
| Every vector must be loaded before a single use | Price both load and compute | At one 32-bit write per local clock the deep pipeline leads 5.74 to 5.09 million/s. With a common 30-million-word/s cap, refinement leads 2.288 to 2.044. Both sets of schedules were checked in RTL. The smooth model crosses near 112 million words/s. |
| Original serial chips | Direct accumulation | In the [serial comparison](results/performance.csv) the direct design reached 2.58 million/s versus 1.07 with a transpose and a single-query bucket. The new interleaved systems assume already packed planes. |

The [system results](results/systems.csv), [latencies](results/latency.csv) and [bandwidth sweep](results/bandwidth.csv) use FPGA route estimates and simulation. Rates assume a sink that always accepts results. No asynchronous crossing, contention, unmodeled transpose or overlapping load is priced. Repeating 16 pages measures capacity. Duplicate answers should be cached in deployment. The earlier 44.73-million-word/s crossover applies only to two simpler designs. It should not guide selection between refinement and the deeper baseline.

## Evidence that could change the decision

1. Obtain approved post-recovery samples and the downstream contract. Freeze training and evaluation traces before tuning. Include collisions, very close scores, common offsets, clipping and gain shifts. A need for absolute correlation, confidence, a detection threshold, soft decoding or a ranking can invalidate the index-only transformation.
2. Compare the refined, ordered, direct-minimum, full-width early-stop and deep full-score systems at the same accepted rate. Include direct serial processing where appropriate. Charge for data representation, admission, ordering, writes, clock boundaries, idle periods and drain. Record the queue tail as well as steady service. Variable latency can reveal input information or require padding.
3. Measure whole-board energy and worst response time under the same interface. The refined design's 78.3% reduction in settled FPGA sink changes and the standard-cell pin estimates provide a reason to test. Neither measures system energy. The one-stage direct minimum even has slightly lower modeled steady pin charging than refinement.
4. Advance only if the end-to-end gain exceeds measurement uncertainty and integration cost while meeting the worst deadline. Stop if data movement, low demand or downstream score requirements erase the advantage.

The [audit](audit/novelty.md) identifies prior trellis normalization, interleaving, early termination and verified receiver hardware. The candidate research contribution is the exact state characterization, the nested exclusion proof and a checked synthesis of the first safe decision. Priority, licensing, IP clearance, production qualification, customer demand and dollar savings remain open.

# Turning the smallest decision state into hardware

This deliberately small experiment connects the [state theorem](../../proof/STATES.md) to real logic. It specializes to [four six-chip templates](../../specs/tiny.json) with three signed bits per chip. The larger experiment uses arithmetic because a literal table with all 32-bit plane values as addresses would already be enormous.

From the project root, run `python3 reproduce.py minimal`. To instantiate the result in Verilog, compile [tiny_minimum.v](../../rtl/tiny_minimum.v) from that root and retain [tiny_minimum.hex](../../rtl/tiny_minimum.hex) for its ROM initialization. Its protocol is the variable-length protocol in the main [contract](../../proof/PROOF.md).

[The compiler](build.py) starts from all rows possible at gap zero. For each reachable state it tries each of 64 input planes. It forms the next relative costs, removes impossible rows at their best suffix corner, and interns equal signatures at equal depth. A single remaining winner is encoded immediately. There is no full-answer oracle in table generation.

| Code | Meaning |
|---|---|
| 0 | Fresh input |
| 1 through 33 | Distinct unresolved futures after one plane |
| 34 through 57 | Distinct unresolved futures after two planes |
| 58 and 59 | Unreachable |
| 60 through 63 | Final indices 0 through 3 |

There are 33 mutually distinguishable **unresolved** functions after the first word. Five bits cannot separate them. The six-bit implementation even encodes depth and terminal labels. This is the information width. Physical registers for reset, memory response and output service are additional.

[The checker](check.py) elaborates the emitted ROM with Yosys and verifies its shape, ports and initialization. It independently forms all original signed scores and groups the entire remaining answer arrays by prefix. Every reached edge must go to the correct future function. Constant arrays must cause immediate termination, while equal nonconstant arrays must share the same code at equal depth. This verifies all 3,712 actual state-word combinations. A SAT proof with an unconstrained table output verifies the one-step protocol. Icarus then checks every one of the 262,144 complete inputs against the signed reference at the required response time.

[The technology test](gates.py) takes a representative prefix for each reachable nonterminal, follows it with each possible next word and completes the vector with zeros. It checks those 3,712 queries using the actual iCE40 simulation models. This provides transition coverage of the mapped machine. The universal semantic checks apply at RTL.

| Design | Packed cells | RAM blocks | Seed-1 MHz |
|---|---:|---:|---:|
| Full scores | 109 | 0 | 93.62 |
| Original Q=4 | 144 | 0 | 52.59 |
| Exact state table | 23 | 6 | 131.30 |

The ROM uses 24,576 bits, 22,272 at reachable addresses, versus a raw 524,288-bit truth table. At equal frequency, full arithmetic's three-slot interval is shorter than the state table's mean 3.412 slots. The latter has a higher routed frequency estimate in this one placement. These designs spend different resources. No total area or energy ordering follows. See [mapping](../../results/minimal/mapping.json), [proof](../../results/minimal/proof.json) and [mapped transitions](../../results/minimal/gates.json). This three-design study is counted separately from the main 29-engine and six-source benchmarks.

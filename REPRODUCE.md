# Reproducing Decision-First Computing

Work from the directory containing `reproduce.py`. Use a fresh extracted copy for rebuilding. Each stage writes only local outputs, and a number of checks intentionally reject stale files. The release includes the generated RTL, the frozen data and results, the proof queries and portable tables of mapped cells. No online service is needed to inspect them.

## Level 1. Inspect and replay the supplied runs

Use Python 3.10 or newer without `-O`. The checkers use assertions. No Python packages are needed until PDF production. Use a C++17 compiler for network replay and the counts. The unanchored counter uses the unsigned 128-bit integer extension in Clang or GCC. The archived manifest covers every other member of the source distribution. In the extracted directory you can verify it with `shasum -a 256 -c SHA256SUMS` on macOS or `sha256sum -c SHA256SUMS` on Linux.

```sh
python3 reproduce.py check
python3 tests/evidence.py
python3 tests/bus.py
python3 tests/replay.py fast boundpair pipe
python3 examples/throughput/study.py replay
python3 bench/system_pins.py replay refined deep
```

The first check compares the retained specification, compiler output, RTL, solver queries, proof status, counts, model dependencies, mapped data, CSVs, memory sources and timing records. It does not call the solvers. The second reopens the implementation archive and recomputes cell counts and timing summaries from raw tool outputs. The third verifies every recorded adaptive bus slot, including invalid holds, plus the supplier sweep and a deliberate wrong-word test. The fourth compiles the independent Boolean simulator and regenerates a stimulus for every design named. It compares every query and all transition counts with the recorded runs. To repeat all 52 mapped network simulations use `python3 tests/replay.py --all`.

The optional [implementation archive](output/implementation-evidence.zip) contains FPGA and standard-cell JSON netlists, nextpnr reports, IceTime timing reports, combinational equivalence networks and RTL test patterns. Its index records a SHA-256 before and after replacing the private CAD installation prefix with `OSS_CAD_SUITE` in file locations and internal names. No placement or logic value is changed. The archive excludes device programming files and the standard-cell library. The machine-independent simulation tables under `work/activity` are byte-identical to the measured ones.

The follow-up archive also contains the checked nested-translation queries, every memory system's netlist and timing, controller-only pin models, latency data and the stressed reorder-buffer trace. To repeat the additional FPGA memory simulations without place and route, use the [portable replay script](tests/replay_memory.py), which checks both identities and stages the matching inputs itself. The command retains the staged inputs, results, and a final verification receipt in a new `work/memory-replay-*` folder.

```sh
python3 tests/replay_memory.py refined ordered
```

## Level 2. Inspect an actual decision

The HTML file is self-contained. In a local browser, edit the 32 inputs or switch among the seven prepared examples. `node tests/demo.mjs` tests the same JavaScript model and mocked controls without a browser. Its checks include all four policies, changed completions, possible-winner corners, the signed reference, invalid input and boundary values. The result record is explicit about the lack of a browser layout test.

Install [OSS CAD Suite](https://github.com/YosysHQ/oss-cad-suite-build) and put its bin directory on PATH. Alternatively set `OSS_CAD_SUITE` to the installation root, preferably with no spaces in the path. Commands use `work/home` for the tool wrappers. The Mac capture used the project-local suite discovered by [common.py](src/common.py), which also handles the Icarus subprogram path.

```sh
python3 reproduce.py example
python3 src/generate.py specs/radio.json -o work/example.v
python3 src/generate.py specs/radio.json --mode boundpair -o work/compact.v
python3 src/generate.py specs/radio.json --mode pipe -o work/reference.v
```

The example runs Icarus against [the shipped bucket RTL](rtl/fast.v). It consumes 0x55c568bb, 0x7dd6e400 and 0xf8ebb27d, observes 16, 7 and 1 live lanes, and returns 3. A following zero vector returns 0 after 12 reads. See [the recorded trace](results/worked.csv) and the [waveform](results/decision.vcd). If you open the waveform, the clock period is arbitrary. The testbench establishes functional timing in cycles.

## Level 3. Verify a particular instance

For an integrated build run `python3 synthesize.py specs/radio.json --map`. It copies the specification into a new build directory, derives the bucket size, emits and independently checks both the stable full reference and the original-placement bucket, then maps them for iCE40. Omit `--map` to skip the mapping. Use the printed folder and require `verified.json`, which is written only after success. Inspect its two linked records for the exact obligations. Each run has a new directory. Failed attempts leave diagnostic logs.

The arithmetic checker consumes a JSON specification and an emitted original-placement file. This is the entry point for a new bank.

```sh
python3 src/generate.py specs/radio.json --mode fold -o work/candidate.v
python3 proof/check_file.py specs/radio.json work/candidate.v --mode fold
python3 src/generate.py specs/radio.json --mode fixed -o work/base.v
python3 proof/check_file.py specs/radio.json work/base.v --mode fixed
```

Use only locally trusted paths and RTL. The scripts pass filenames to CAD tools. Use simple project-relative filenames without shell or Yosys metacharacters. The compiler accepts 2 to 64 distinct binary rows of equal length and weight, 1 to 256 columns, and a signed width of 2 to 32. Text order runs from chip 0 on the left to the last chip on the right. A `1` denotes a +1 multiplier. Column j maps to bus bit j. The compiler removes each common positive and ignores common negatives. The objective must be `argmax_bipolar` and the tie rule `lowest_index`. A supplied `--bits` override must be supplied to both programs. For `fold` and `plain`, if you override the automatic choice of bucket use the matching `--q` on the checker. The hardware choices are powers of two through 64. Compact pair always uses Q=1.

The original validator supports `fold`, `plain` and `fixed`. The retiming, compact-pair, pipeline, memory and mapped checkers bind the named experiments only. Extrapolating the result to a changed specification requires new instance checks. No claim is made that every possible instance within the input parser limits will fit a device or complete verification in practical time.

For the primary instance the proof chain can be run without the benchmark mappings.

```sh
python3 proof/verify.py fold fixed q1
python3 proof/retime.py fast
python3 proof/retime.py rtmin
python3 proof/retime.py lift
python3 proof/bounded.py
python3 proof/pipeline.py
python3 proof/memory.py
python3 tests/recheck.py
python3 tests/negative.py
```

The SAT queries use `sat -verify -prove-asserts` or an explicit miter property. The time-step checks prove one arbitrary transition under induction, with no input distribution assumptions. The independent arithmetic lemmas use Z3 over integers. The readable [composition](proof/PROOF.md) and [extensions](proof/EXTENSIONS.md) are essential to the argument. The printed SAT success lines in the JSON files are records of solver runs, not proof objects intended for a third-party proof kernel.

Run `python3 reproduce.py small` to check the complete tiny miter and bit-parallel truth table. Run `python3 reproduce.py states` for the information bound. The latter cross-checks signatures against every tiny future map, uses exact rational linear algebra on the radio bank and evaluates two finite counts. [The state appendix](proof/STATES.md) explains why lower and upper counts give exactly the same bit width.

## Level 4. Rebuild the study

The recorded system used arm64 macOS, Python 3.14.7, Apple Clang 21, Node 24.14.0, OSS CAD Suite 2026-12-15, Yosys 0.72+2, nextpnr-ice40 0.11.1-179-g2747fb63, Z3 4.15.5, Icarus 14.0 development, Yosys ABC, IceTime and Tectonic 0.17.0. See [tool versions](results/tools.json). Exact output hashes may differ with installation paths, tool versions, floating-point libraries or seeds. Timings are host-dependent. On this shared host, even one nominally small solver check could take minutes. The tiny monolithic miter took about 28 minutes. The bundled evidence avoids requiring a full rebuild to inspect the result.

Only the Nangate45 remapping and associated source-pin stimulus regeneration need an external data file. Obtain the [OpenROAD-flow-scripts typical library](https://github.com/The-OpenROAD-Project/OpenROAD-flow-scripts/blob/master/flow/platforms/nangate45/lib/NangateOpenCellLibrary_typical.lib) with Git blob `90e4afb274cfc6514c587c434c77903d554117d1`. Check the checksum before use. The library is a research model and is not redistributed.

```sh
mkdir -p work
curl -fL -H 'Accept: application/vnd.github.raw+json' \
  https://api.github.com/repos/The-OpenROAD-Project/OpenROAD-flow-scripts/git/blobs/90e4afb274cfc6514c587c434c77903d554117d1 \
  -o work/typ.lib
shasum -a 256 work/typ.lib
```

The required SHA-256 is `8d540a4d4cf6d09d27c87ad067857a9c0c2eeb023ab7a56e058cd3113db4e9b1`. The mapping script also checks this, the capacitance unit, voltage and representative pin functions. Use [the documented data sources](data/README.md) for attribution and optional independent verification of the capture histogram. The bundled compressed image subset and histogram suffice to regenerate the inputs. The original capture payloads are unnecessary.

Run `python3 reproduce.py full` for the following stages, or substitute any one stage name for `full`. `JOBS` controls parallel CAD tasks, default 3. Use `JOBS=1` on resource-constrained machines. Wall-clock limits on some commands fail the stage rather than admitting incomplete evidence. After a timeout, inspect the logged stage and resume completed substeps only after checking their digests. A previously completed FPGA map or route is reused only when its inputs, command, version and output agree.

| Stage | Effect |
|---|---|
| `generate` | Emits the named instances and proof prerequisites. The two memory source files are separate synthesizable wrappers. |
| `vectors` | Regenerates four sets of signed input vectors, full answers and expected stopping depths, using seed 0xDAC025. Checks cost and bipolar differences. |
| `proof` | Original and retimed proofs, compact and pipelined proofs, source controllers, custom bank, mutations and repeatability. |
| `small` | Complete tiny RTL versus direct sums, then unknown-initial-state truth tables. |
| `minimal` | Smallest-width transducer, exact suffix-array check, controller SAT, exhaustive RTL, three placements and all mapped transition cases. |
| `states` | C++ interval enumeration, constructive prefix proof and unanchored Python / C++ compatibility-set count with a reduced-case Python cross-check. |
| `rtl` | Icarus, directed, random and stalled tests, the worked example, plane-order experiments, possible-candidate counts and JavaScript. |
| `fpga` | Yosys `synth_ice40` and nextpnr HX8K-CT256. Twenty-two 12-bit designs get three placements each. Four word-width and three transfer circuits get one each. Four fresh seed-11 placements use hard constraints and IceTime. |
| `mapped` | Compares every output and next-state bit of the three main adaptive FPGA mappings using ABC. Checks all observed Boolean cones. |
| `gate` | Slow Icarus cross-check using the actual FPGA simulation library on folded, fixed and retimed bucket instances. |
| `cells` | Standard-cell mappings for 23 engines. All use the same DFF mapping and ABC transformation sequence, captured in each record. |
| `switching` | Simulates 29 FPGA and 23 standard-cell networks, checks stale-dependency rejection and tests the common-prefix guard. |
| `memory` | Loads 16-page memories, verifies 208 RTL queries per system, remaps six systems, runs three placements per system, simulates the complete mapped RAM ports and logic, and checks a common write-bandwidth cap in RTL. |
| `throughput` | Adds the deep conventional and parallel bare cores, full-width pair control, nested and direct normalization, schedules, in-order output, two-stage lemma, six new synchronous implementations, three further timing constraints, controller pin traces, workloads and independent adversarial schedules. See [the ports and test details](examples/throughput/README.md). |
| `tables` | Checks record digests, activity totals, clock edges and schedules. Writes all three CSVs. |
| `paper` | Regenerates vector figures and numeric tables and compiles the report. Requires ReportLab, pypdf and Tectonic. Set `FIGURE_PYTHON` for a separate Python or `TEX_BUNDLE` for an existing offline Tectonic bundle. |
| `check` | Recomputes the retained numerical tables and checks their provenance. |

The supplementary [small state-machine study](examples/minimal/README.md) adds three placements. It requires the generated initialization file beside the other RTL. Its resource counts are reported separately.

The paper source can also be compiled using the included figures and tables, with `tectonic paper/main.tex`. The main text contains observations specific to the supplied runs. For a different device, codebook or tool version, regenerate all tables and review the human conclusions before using them. To recreate the archive from a full rebuild use `python3 release.py implementation` followed by `python3 release.py package`.

## Reading the measurements

The descriptions below start with the original single-query study. Sections 21 through 26 of the paper and the [pipelined system guide](examples/throughput/README.md) describe the main follow-up. Its CSVs have six system rows, 78 distribution rows and 102 shared-bandwidth rows. Its fixed-precision control uses 20 edges bare or 21 including a synchronous read and a 12-edge issue interval. No interleaved version reads a speculative suffix. The finite-run figures use all responses, the capacity estimates use the long-run words per input and the mapped-window figures use the actual response count. These are separate denominators.

For a measurement rebuild use `python3 reproduce.py throughput` after the original proofs, workload files and source experiments. `python3 tests/schedules.py --verify` independently checks every tight stopping depth from the signed inputs. `python3 proof/refinement.py` checks the nested translation lemma. `python3 proof/contexts.py` checks the controller and memory transition for each interleaved datapath. `python3 proof/order.py` checks its in-order wrapper. [Proof boundaries](proof/PIPELINES.md) explain the mathematical induction and what is assumed about the interface.


**Area.** LUT, DFF and carry counts refer to the unplaced FPGA netlist. Packed logic cells come from nextpnr and can overlap arithmetic resources. Nangate45 area sums the cells in a separate mapping, with no floorplan or physical signoff. All twelve memory systems have two block RAMs each. Counting one 32-bit logical read entails two simultaneous 16-bit primitive reads.

**Timing.** The common sweep requests 40 MHz with timing failures allowed to reveal achieved frequencies. Reported estimates use the internal routed frequency, with no pin constraints or external interface model. The separate hard-limit runs do not allow timing failure. The standalone variable design accepts P useful words, spends one more slot to retire and includes that slot in latency and throughput. The full pipeline accepts 12 words per query with an inclusive latency of 15 slots. Its results can overlap the next input. Sink backpressure is excluded. A stall is an additional slot.

**Memory.** The standalone trace holds the last useful word on retirement. The synchronous source can speculatively issue one extra read. Demand waits an extra cycle after each nonfinal word. For each source, 875 batches of 16 use four copies of the 3,500 inputs. This alignment preserves the distribution. Only the second lap contributes steady rates and switching. The separate fresh-batch model takes 192 input writes and runs the first lap through its last response, including one wrap read for variable engines or four reads for the pipeline. Data on the input bus during reset are already in plane order. The cost of converting a 12-bit chip stream into the register buffer is reported separately. Loaded transitions count isolated batches, with registers set to zero before the first write. They exclude changes across successive batch boundaries. The core-only sensitivity test for an adaptive controller warms the trace with the last of the 3,500 queries. An invalid read holds the last issued word on the data bus. The source testbench checks both data and valid on each active slot, and the memory output and write history after every read, including page wrap.

**Write bandwidth.** Fresh-batch timing in the original source table assumes one 32-bit write per local clock while loading. [The supplier sweep](results/supply.csv) prices the same absolute write cap for each independently clocked system. At a cap R in million words per second and f in MHz, a batch requires ceil(192 f / min(R,f)) local ticks for loading, followed by the same query and drain schedule. At R=30 the HDL tests insert the corresponding reset-held idle cycles for all six systems. The fractional-cycle model has a smooth crossover useful for sensitivity analysis. Neither estimate prices an asynchronous clock crossing, arbitration, overlap, packing or contention. The isolated loading activity numbers refer to uninterrupted writes only.

**Switching.** The simulator evaluates settled pre-edge values, including primary-input fanout, LUT truth tables, carry primitives, flip-flop enables and reset logic. Clock pin edges count both polarities independently. For a device row, the sink count is the number of changes at non-clock mapped input pins. The RAM simulation counts both primitive control/data ports and four additional RAM clock pins per system. It does not count transitions internal to the memories. Initial states of the activity models are zero before a reset. Correctness does not rely on that initialization in the original or retimed proofs. Summaries of nominal standard-cell pin charging use 0.5 × 1.10² × fF-transitions / 1000 in pJ. Cell internals, glitches, routing, clock distribution, memories and leakage are unknown. Adding 1 or 5 fF at each input is only a sensitivity test. The original stand-alone FPGA and standard-cell runs verify 677,989 and 522,151 answers respectively, with repeated inputs across designs and widths. These are not independent physical observations.

**Scope.** Random and adversarial simulations test implementations, timing, flags, cancellations and performance. All-input equivalence follows from the checked instances and the explicit mathematical arguments. Neither task accuracy nor random agreement substitutes for that proof.

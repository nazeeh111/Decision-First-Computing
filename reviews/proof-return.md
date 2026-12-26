**PASS** for packet `b57186755ac734971d3ee2179ec6a383148b7afd24cfbc6421006517eb8dd64c`. No consequential findings.

The two pinned cores should return the lowest row index maximizing the exact bipolar score for every signed 12-bit vector of 32 columns, subject to the reset, handshake and cancellation contract. Their response times may differ.

- `proof/PROOF.md:14–30`, `proof/verify.py:155–240,307–349` and `rtl/fold.v:39–156` agree on the arithmetic. The reference maximum is 65,520. The folded discard threshold of 13 guarantees a gap of at least 10 against a surviving witness. Even the worst suffix leaves a strictly positive cost difference.
- `proof/verify.py:81–153,242–305`, `rtl/fixed.v:39–145` and `rtl/fold.v:158–198` preserve the count bindings, stable ties and transaction order. Reset aborts pending work. Only the fixed core accepts a new vector on retirement.
- Independent in-memory checks matched all 4,096 signed recodings, all 65,535 nonempty winner masks, the finite control transitions, and 20,288 direct-score comparisons using the reconstructed RTL equations. These included 4,232 tied maxima and all 16 sign shortcuts.

I read all nine pinned members, including `reviews/brief.md`, `specs/radio.json`, `src/common.py` and both `results/proof/*.json` records. The records match the pinned checker, specification and RTL hashes. I did not rerun the solvers or inspect unpinned logs. A fresh `python3 proof/verify.py fold fixed` run reproducing the recorded harness hashes and solver results would resolve that remaining evidence limitation. No files changed.

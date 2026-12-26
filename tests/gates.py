"""Cross-check the FPGA cell simulator against the OSS CAD Suite Verilog models.

Use the same vectors as sim.py --gate --limit 8, with a long timeout for vvp.
This extra cross-check is optional. The ordinary full-set gate runs are in activity.py.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'bench'))
import sim
from common import init, run, jobs
from concurrent.futures import ThreadPoolExecutor


def slow_run(cmd, log, timeout=1200):
    return run(cmd, log, timeout=14400 if cmd[0] == 'vvp' else timeout)


if __name__=='__main__':
    init()
    sim.run=slow_run
    names=sys.argv[1:] or ['fold', 'fixed', 'fast']
    with ThreadPoolExecutor(max_workers=jobs()) as pool:
        list(pool.map(lambda name: sim.simulate(name, limit=8, gate=True), names))

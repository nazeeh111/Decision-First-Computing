"""Tool adapters. All commands are run from the project root."""
from pathlib import Path
import os, json, subprocess, shutil, hashlib, time

ROOT = Path(__file__).resolve().parents[1]
LOCAL = ROOT.parent / '.validation/eddy/oss-cad-suite'
CAD = Path(os.environ.get('OSS_CAD_SUITE', LOCAL)).expanduser().resolve()
WORK = Path('work')
ENV = os.environ.copy()
if (CAD / 'bin/yosys').is_file():
    ENV['PATH'] = str(CAD/'bin') + os.pathsep + ENV.get('PATH','')
# Some OSS CAD wrappers do not quote $HOME. Use a project-relative path.
ENV['HOME'] = 'work/home'
ENV['LC_ALL'] = 'C'


def init():
    os.chdir(ROOT)
    for p in ['results', 'work/home', 'rtl']:
        Path(p).mkdir(exist_ok=True, parents=True)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def save_json(path, obj):
    p = Path(path)
    p.parent.mkdir(exist_ok=True,parents=True)
    p.write_text(json.dumps(obj, indent=2, sort_keys=True)+'\n')


def run(cmd, log, timeout=1200):
    """Log combined output, fail closed on nonzero exit or timeout."""
    log = Path(log)
    log.parent.mkdir(parents=True,exist_ok=True)
    with log.open('w') as f:
        start = time.monotonic()
        p = subprocess.run([str(s) for s in cmd], stdout=f, stderr=subprocess.STDOUT,
                           env=ENV, timeout=timeout)
    if p.returncode:
        raise RuntimeError(f"{cmd[0]} returned {p.returncode} in {log}\n{log.read_text(errors='replace')[-1200:]}")
    return round(time.monotonic()-start,3)


def ivl():
    p = CAD/'lib/ivl'
    extra = []
    if p.exists() and ' ' in str(p):
        path = os.path.relpath(p)
        if ' ' in path:
            raise ValueError("Put OSS CAD Suite in a space-free directory or under the project")
        extra = ['-B'+path]
    return ['iverilog', *extra, '-g2012']


def ice_model():
    if (CAD/'share/yosys/ice40/cells_sim.v').is_file():
        return CAD/'share/yosys/ice40/cells_sim.v'
    return Path(subprocess.check_output(['yosys-config','--datdir'],env=ENV).decode().strip())/'ice40/cells_sim.v'


def jobs():
    return int(os.environ.get('JOBS','3'))

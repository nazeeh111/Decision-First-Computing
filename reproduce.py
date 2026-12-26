"""Run a stage of the Decision-First experiments. See REPRODUCE.md for inputs."""
from pathlib import Path
import argparse,os,sys,subprocess,shutil
ROOT=Path(__file__).resolve().parent
sys.path[:0]=[str(ROOT/'bench'),str(ROOT/'src')]
from common import init,sha
from designs import emit
from report import RADIO,DIGITS,WIDTHS,ASIC
from resident import DESIGNS as SOURCES
from asic import library

ORIGINAL=['fold','fixed','plain','q1','q2','q8','q16','tiny_fixed','tiny_fold',
          'digits_fixed','digits_fold','b8_fixed','b8_fold','b16_fixed','b16_fold']
RETIME=['fast','rtmin','lift','b8_fast','b16_fast']
CHIP=['stream','buffer','bufref']
ALL=RADIO+DIGITS+WIDTHS


def call(*args):
    print('+',' '.join(map(str,args)),flush=True)
    subprocess.run(list(map(str,args)),check=True)


def py(program,*args):
    call(sys.executable,program,*args)


def generate():
    for name in sorted(set(ORIGINAL+RETIME+ALL+['digits_q1'])):
        p=emit(name)
        print(p,sha(p)[:16])


def vectors():
    py('bench/vectors.py')


def proof():
    py('proof/verify.py',*ORIGINAL)
    for n in RETIME:
        py('proof/retime.py',n)
    for p in ('proof/bounded.py','proof/pipeline.py','proof/memory.py',
              'tests/recheck.py','tests/negative.py','tests/spec.py'):
        py(p)


def small():
    py('proof/small.py')
    py('proof/exhaust.py')


def minimal():
    for step in ('build','check','measure','gates'):
        py('examples/minimal/'+step+'.py')


def states():
    py('proof/states.py')
    py('proof/recount.py')


def rtl():
    py('tests/wave.py')
    py('bench/sim.py','--limit','24',*[n for n in ALL if n not in CHIP],'digits_q1')
    py('bench/sim.py','--limit','8',*CHIP)
    py('bench/limits.py')
    py('bench/possibility.py')
    call('node','tests/demo.mjs')


def fpga():
    py('bench/synthesis.py','--seeds','3',*RADIO)
    py('bench/synthesis.py','--seeds','1',*DIGITS,*WIDTHS)
    py('bench/clockcheck.py')


def mapped():
    py('proof/mapped.py')
    py('tests/cones.py')


def gate():
    py('tests/gates.py')


def cells():
    library()
    py('bench/asic.py',*ASIC)


def switching():
    py('bench/activity.py',*ALL)
    py('bench/activity.py','--kind','libmap',*ASIC)
    py('tests/stale.py')
    py('bench/offset.py')


def memory():
    py('bench/source_test.py',*SOURCES)
    py('bench/resident.py','--seeds','3',*SOURCES)
    py('bench/ebr.py',*SOURCES)
    py('bench/supplier.py')


def throughput():
    # Keep the original trials separate. Reuse their objective and proofs.
    library()
    py('src/deep.py')
    py('bench/synthesis.py','--seeds','3','deep','parallel')
    py('bench/asic.py','deep')
    py('proof/deep.py')
    py('proof/parallel.py')
    py('proof/refinement.py')
    py('examples/throughput/study.py','simulate')
    py('examples/throughput/study.py','measure')
    py('bench/resident.py','deep')
    py('bench/source_test.py','deep')
    py('bench/ebr.py','deep')
    py('bench/scaling.py','--cap-deep')
    py('examples/throughput/place.py')
    py('proof/contexts.py')
    py('proof/order.py')
    py('bench/clockcheck.py','deep','interleaved','refined')
    py('bench/visits.py')
    py('bench/visits.py','--limited')
    py('bench/tagged_activity.py')
    py('bench/system_pins.py','map')
    py('bench/system_pins.py','measure')
    py('bench/scaling.py')
    py('tests/schedules.py')


def tables():
    py('bench/report.py')
    py('bench/source_summary.py')


def paper():
    # Figures are already distributed. Regenerate with a Python that has reportlab.
    for script in ('paper/figures.py','paper/tables.py','paper/batches.py'):
        call(os.environ.get('FIGURE_PYTHON',sys.executable),script)
    out=Path('work/publication')
    out.mkdir(exist_ok=True)
    dest=Path('output/pdf')
    dest.mkdir(exist_ok=True,parents=True)
    args=['tectonic','--keep-logs','--outdir',out]
    if os.environ.get('TEX_BUNDLE'):
        args+=['--bundle',os.environ['TEX_BUNDLE'],'--only-cached']
    call(*args,'paper/main.tex')
    log=(out/'main.log').read_text(errors='replace')
    assert all(s not in log for s in ['Overfull','undefined references','undefined on input line'])
    shutil.copyfile(out/'main.pdf',dest/'decision-first.pdf')
    print(dest/'decision-first.pdf')
    call(os.environ.get('FIGURE_PYTHON',sys.executable),'tests/paper.py')


def check():
    py('tests/check_results.py')
    py('bench/scaling.py','--verify')
    py('tests/schedules.py','--verify')


def example():
    py('tests/wave.py')


STAGES=[generate,vectors,proof,small,states,minimal,rtl,fpga,mapped,gate,cells,switching,memory,throughput,tables,paper,check]
DISPATCH={f.__name__:f for f in STAGES+[example]}


if __name__=='__main__':
    if not __debug__: raise RuntimeError('enable Python assertions')
    init()
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage',choices=['full',*DISPATCH])
    stage=parser.parse_args().stage
    if stage=='full':
        library()
        for f in STAGES: f()
    else:
        DISPATCH[stage]()

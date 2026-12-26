"""Replay archived RAM-backed FPGA cells in a new local study.

No CAD, place-and-route database, prefix restoration or PDK required. Use
the path-normalized network as a separate input with its own digest and
check all observed fields against the run on the original network.
"""
import argparse,collections,os,json,sys,shutil,zipfile,tempfile,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'bench'))
import ebr,tagged_activity
from visits import MODES
from common import init,ROOT,sha,save_json
if not __debug__:raise RuntimeError('checks require assertions')
get=lambda p:json.loads(Path(p).read_text())


def compare(archive,entries,name):
    report=Path('results/resident',name)
    member=Path('work/source',name,'net.json')
    pinned=get(ROOT/report/'map.json')
    reference=get(ROOT/report/'mapped.json')
    entry=entries[member.as_posix()]
    assert reference['net']==pinned['net']==entry['original']
    portable=archive.read(member.as_posix())
    assert hashlib.sha256(portable).hexdigest()==entry['archived']
    nodes=json.loads(portable)['modules']['resident']['cells']
    assert collections.Counter(c['type'] for c in nodes.values() if c['type']!='$scopeinfo')==pinned['cells']
    member.parent.mkdir(parents=True,exist_ok=True)
    member.write_bytes(portable)
    # This temporary study uses a distinct map record for its actual input.
    # The two independent digests remain available while comparing outputs.
    save_json(report/'map.json',dict(pinned,net=sha(member),original=pinned['net']))
    if name=='deep':ebr.check(name)
    else:tagged_activity.measure(name)
    observed=get(report/'mapped.json')
    assert observed['net']==entry['archived']
    assert observed.keys()==reference.keys()
    for key in sorted(reference):
        if key not in ('seconds','net'):
            assert reference[key]==observed[key],(name,key)
    print(name,'addresses, outputs, timing and every activity counter match',flush=True)


def main(names):
    init()
    with zipfile.ZipFile('output/implementation-evidence.zip') as archive:
        entries=json.loads(archive.read('index.json'))['files']
        scratch=Path(tempfile.mkdtemp(prefix='memory-replay-',dir=ROOT/'work'))
        print('Replay evidence in',scratch.relative_to(ROOT),flush=True)
        try:
            os.chdir(scratch)
            for folder in ['bench','rtl','specs','src','examples/throughput']:
                shutil.copytree(ROOT/folder,folder,ignore=shutil.ignore_patterns('__pycache__'))
            for file in ('work/radio/cases.txt','results/radio.json'):
                Path(file).parent.mkdir(parents=True,exist_ok=True)
                shutil.copyfile(ROOT/file,file)
            for n in names:compare(archive,entries,n)
            save_json('verified.json',dict(status='PASS',models={
                n:sha('results/resident/'+n+'/mapped.json') for n in names},
                archive=sha(ROOT/'output/implementation-evidence.zip'),checker=sha(__file__)))
        finally:os.chdir(ROOT)


if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('names',nargs='*')
    names=args.parse_args().names or ['refined','ordered']
    assert set(names)<=set(MODES)|{'deep'}
    main(names)

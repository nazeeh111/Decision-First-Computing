"""Assemble the optional implementation records or a self-contained source archive."""
from pathlib import Path
import argparse,hashlib,json,zipfile,sys
from reproduce import init,ALL,ASIC,SOURCES,ROOT,py
from common import CAD
from report import get
from collections import Counter


def digest(b):
    return hashlib.sha256(b).hexdigest()


def write(z,key,data):
    assert not key.startswith('/') and '..' not in Path(key).parts
    assert b'/Users'+b'/' not in data and b'/private'+b'/var/' not in data,key
    zi=zipfile.ZipInfo(key,(2026,12,26,0,0,0))
    zi.external_attr=0o100644<<16
    zi.compress_type=zipfile.ZIP_DEFLATED
    z.writestr(zi,data,compresslevel=5)


def implementation():
    target=Path('output/implementation-evidence.zip')
    records={}
    with zipfile.ZipFile(target,'w') as z:
        def put(path,expected=None):
            data=Path(path).read_bytes()
            first=digest(data)
            assert expected is None or first==expected,path
            # Only replace the installation directory in source-location
            # attributes and internal net names. No HDL or function changes.
            for prefix in [str(CAD),str(CAD).replace(' ','$20')]:
                data=data.replace(prefix.encode(),b'OSS_CAD_SUITE')
            assert path not in records
            records[path]={'original':first,'archived':digest(data)}
            write(z,path,data)

        for n in ALL+['deep','parallel']:
            f=Path('results/chips')/n
            put(f'work/chips/{n}/net.json',get(f/'map.json')['sha256'])
            for p in sorted(f.glob('route*.json')):
                put(f'work/chips/{n}/{p.name}',get(p)['sha256'])
        for n in ASIC+['deep']:
            put(f'work/libmap/{n}/net.json',get(f'results/libmap/{n}.json')['net'])
        for n in SOURCES:
            f=Path('results/resident')/n
            put(f'work/source/{n}/net.json',get(f/'map.json')['net'])
            for seed in (1,2,3):
                put(f'work/source/{n}/pnr{seed}.json',get(f/f'route{seed}.json')['report'])
            r=get(f/'test.json')
            put(f'work/source/{n}/bank.sv',r['tb'])
            put(f'work/source/{n}/pat.hex',r['stim'])
            cap=get('results/supply.json')['checks'][n]
            put(f'work/supplier/{n}/slower.hex',cap['pattern'])
            put(f'work/supplier/{n}/slower.sv',cap['harness'])
            if n!='pipe':
                put(f'work/source/{n}/prefetch.txt',get(f/'prefetch.json')['trace'])
        for n in ('deep','wide','normalized','interleaved','refined','ordered'):
            f=Path('results/resident',n)
            put(f'work/source/{n}/net.json',get(f/'map.json')['net'])
            for seed in (1,2,3):
                put(f'work/source/{n}/pnr{seed}.json',get(f/f'route{seed}.json')['report'])
            if n=='deep':
                for p,k in [('pat.hex','stim'),('bank.sv','tb')]:
                    put('work/source/deep/'+p,get(f/'test.json')[k])
                for p,k in [('slower.hex','pattern'),('slower.sv','harness')]:
                    put('work/supplier/deep/'+p,get(f/'limited.json')[k])
            else:
                for k in ('test','limited'):
                    put(f'work/source/{n}/{k}.hex',get(f/(k+'.json'))['pattern'])
            info=get(f'results/pins/{n}/map.json')
            put(f'work/pins/{n}/net.json',info['net'])
            put(f'work/pins/{n}/controller.v',info['source'])
        put('work/deep/rtl.mem',get('results/deep/simulation.json')['pattern'])
        put('work/queue/queue.hex',get('results/schedules.json')['pattern'])
        for n in ('fast','pipe','rtmin','boundpair','deep','interleaved','refined'):
            put(f'work/clock/{n}.json')
            put(f'work/clock/{n}.rpt')
        for n in ('fast','boundpair','rtmin'):
            r=get('results/equivalence/'+n+'.json')
            for label in ['rtl','device']:
                put(f'work/cec/{n}/{label}.blif',r['stages'][label]['blif'])
        small=get('results/minimal/mapping.json')['measurements']
        for suffix,r in small.items():
            put(f'work/minimal/{suffix}/net.json',r['net'])
            put(f'work/minimal/{suffix}/route.json',r['route'])
        sims=['rtl_'+name for name in ALL+['digits_q1']]+['gate_'+name for name in ('fast','fold','fixed')]
        for test in sorted(sims):
            for file in ('tb.sv','pattern0.mem','pattern1.mem'):
                put(f'work/sim/{test}/{file}')
        write(z,'index.json',(json.dumps(dict(
            note='Tool installation directory changed to OSS_CAD_SUITE in path attributes and internal wire names. Original hashes match the measurement records. No bitstreams or third-party PDK are included.',
            files=records),indent=2,sort_keys=True)+'\n').encode())
    print(target,len(records),'files',target.stat().st_size,'bytes',flush=True)


def sources():
    for path in ('README.md','COMMERCIAL.md','REPRODUCE.md','reproduce.py','release.py','synthesize.py','.gitignore'):
        yield Path(path)
    for folder in ('audit','bench','data','demo','paper','proof','results','reviews','rtl','specs','src','tests',
                   'output/pdf','output/diagrams','examples/minimal','examples/throughput','.stackplus-review'):
        for path in sorted(Path(folder).rglob('*')):
            if not path.is_file() or '__pycache__' in path.parts or 'asic' in path.parts: continue
            if path.suffix.lower() not in ['.md','.py','.cpp','.json','.csv','.v','.sv','.tex','.pdf','.gz',
                                           '.mjs','.html','.png','.zip','.vcd','.hex','.cells']: continue
            yield path
    # Portable offline inputs. Every path matches its original solver or run record.
    for group in ('radio','digits','b8','b16'):
        yield Path('work',group,'cases.txt')
    for file in ('custom.json','fold.v','fixed.v'):
        yield Path('work/spec',file)
    for n in ALL:
        for kind in ('chips','libmap') if n in ASIC else ('chips',):
            yield Path('work/activity',kind,n,'cells')
    for name in ('*.sv','*.smt2'):
        for p in sorted(Path('work/proof').glob('*/'+name)):
            if p.parent.name.startswith('negative_'): continue
            yield p
    for n in ('answers.hex','all.sv','control.sv','gates.sv','vectors.hex'):
        yield Path('work/minimal',n)
    yield Path('work/small/sat.log')
    for p in sorted(Path('work/state').glob('histogram-*.txt')): yield p
    yield Path('output/implementation-evidence.zip')


def package():
    target=Path('output/Decision-First.zip')
    py('reproduce.py','check')
    py('tests/evidence.py')
    py('tests/bus.py')
    entries=list(sources())
    assert len(entries)==len(set(entries))
    index=[]
    with zipfile.ZipFile(target,'w') as z:
        for p in entries:
            assert p.is_file() and not p.is_symlink(),p
            b=p.read_bytes()
            index.append(digest(b)+'  '+p.as_posix())
            write(z,'Decision-First/'+p.as_posix(),b)
        write(z,'Decision-First/SHA256SUMS',('\n'.join(index)+'\n').encode())
    with zipfile.ZipFile(target) as z:
        assert z.testzip() is None
        for line in index:
            h,path=line.split('  ',1)
            assert digest(z.read('Decision-First/'+path))==h
    print(target,len(index),'members',target.stat().st_size,'bytes',digest(target.read_bytes()))


if __name__=='__main__':
    if not __debug__: raise RuntimeError('assertions required')
    init()
    Path('output').mkdir(exist_ok=True)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('target',choices=['implementation','package'])
    opt=p.parse_args()
    if opt.target=='implementation': implementation()
    else: package()

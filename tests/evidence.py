"""Check the portable implementation archive back to executable measurement records."""
from pathlib import Path
from collections import Counter
import hashlib,json,zipfile,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from reproduce import init,ALL,ASIC,SOURCES
from report import get
from common import sha
if not __debug__: raise RuntimeError('assertions required')
init()


def read_json(path,original=None):
    entry=index[path]
    if original: assert entry['original']==original,path
    return json.loads(z.read(path))


def frequency(report):
    assert len(report['fmax'])==1
    return next(iter(report['fmax'].values()))['achieved']


def cells(net,module='core'):
    return Counter(c['type'] for c in net['modules'][module]['cells'].values() if c['type']!='$scopeinfo')


def route(prefix,record,original):
    d=read_json(prefix,original)
    assert frequency(d)==record['mhz']
    assert d['utilization']['ICESTORM_LC']['used']==record['lc']
    if 'memory' in record:
        assert d['utilization']['ICESTORM_RAM']['used']==record['memory']
    else:
        assert d['utilization']==record['utilization']


with zipfile.ZipFile('output/implementation-evidence.zip') as z:
    index=json.loads(z.read('index.json'))['files']
    assert len(index)==len(z.namelist())-1 and set(index)|{'index.json'}==set(z.namelist())
    for p,entry in index.items():
        assert not Path(p).is_absolute() and '..' not in Path(p).parts
        assert hashlib.sha256(z.read(p)).hexdigest()==entry['archived']
    for name in ALL+['deep','parallel']:
        f=Path('results/chips')/name
        info=get(f/'map.json')
        actual=cells(read_json('work/chips/'+name+'/net.json',info['sha256']))
        assert actual==info['cells'] and info['rtl']==sha(f'rtl/{name}.v')
        assert info['ff']==sum(n for k,n in actual.items() if k.startswith('SB_DFF'))
        assert info['lut']==actual['SB_LUT4'] and info['carry']==actual['SB_CARRY']
        for path in f.glob('route*.json'):
            r=get(path)
            route(f'work/chips/{name}/{path.name}',r,r['sha256'])
    for name in ASIC+['deep']:
        info=get(f'results/libmap/{name}.json')
        assert cells(read_json(f'work/libmap/{name}/net.json',info['net']))==info['cells']
    for name in SOURCES:
        f=Path('results/resident')/name
        info=get(f/'map.json')
        assert cells(read_json(f'work/source/{name}/net.json',info['net']),'resident')==info['cells']
        for i in range(1,4):
            r=get(f/f'route{i}.json')
            route(f'work/source/{name}/pnr{i}.json',r,r['report'])
        info=get(f/'test.json')
        assert index[f'work/source/{name}/bank.sv']['original']==info['tb']
        assert index[f'work/source/{name}/pat.hex']['original']==info['stim']
        cap=get('results/supply.json')['checks'][name]
        assert index[f'work/supplier/{name}/slower.hex']['original']==cap['pattern']
        assert index[f'work/supplier/{name}/slower.sv']['original']==cap['harness']
        if name!='pipe':
            assert index[f'work/source/{name}/prefetch.txt']['original']==get(f/'prefetch.json')['trace']
    for name in ('deep','wide','normalized','interleaved','refined','ordered'):
        root=Path('results/resident',name)
        meta=get(root/'map.json')
        assert cells(read_json(f'work/source/{name}/net.json',meta['net']),'resident')==meta['cells']
        for i in range(1,4):
            r=get(root/f'route{i}.json')
            route(f'work/source/{name}/pnr{i}.json',r,r['report'])
        if name=='deep':
            for path,k in [('pat.hex','stim'),('bank.sv','tb')]:
                assert index['work/source/deep/'+path]['original']==get(root/'test.json')[k]
            for path,k in [('slower.hex','pattern'),('slower.sv','harness')]:
                assert index['work/supplier/deep/'+path]['original']==get(root/'limited.json')[k]
        else:
            for k in ('test','limited'):
                assert index[f'work/source/{name}/{k}.hex']['original']==get(root/(k+'.json'))['pattern']
        record=get('results/pins/'+name+'/map.json')
        assert cells(read_json(f'work/pins/{name}/net.json',record['net']))==record['cells']
        assert index[f'work/pins/{name}/controller.v']['original']==record['source']
    assert index['work/deep/rtl.mem']['original']==get('results/deep/simulation.json')['pattern']
    assert index['work/queue/queue.hex']['original']==get('results/schedules.json')['pattern']
    for name in ('pipe','fast','boundpair','rtmin','deep','interleaved','refined'):
        report=read_json('work/clock/'+name+'.json')
        r=get('results/clock/'+name+'.json')
        assert frequency(report)==r['nextpnr']>=r['limit']
        assert f"{r['icetime']:.2f} MHz" in z.read('work/clock/'+name+'.rpt').decode()
    for name in ('fast','rtmin','boundpair'):
        r=get('results/equivalence/'+name+'.json')
        for kind in ('rtl','device'):
            assert index[f'work/cec/{name}/{kind}.blif']['original']==r['stages'][kind]['blif']
    for suffix,info in get('results/minimal/mapping.json')['measurements'].items():
        assert cells(read_json(f'work/minimal/{suffix}/net.json',info['net']))==info['cells']
        r=read_json(f'work/minimal/{suffix}/route.json',info['route'])
        assert frequency(r)==info['mhz']
        assert r['utilization']['ICESTORM_LC']['used']==info['lc']
        assert r['utilization']['ICESTORM_RAM']['used']==info['ram']
    for p in Path('results/sim').glob('*.json'):
        count=get(p)
        assert index[f'work/sim/{p.stem}/tb.sv']['original']==count['tb']
        for r in count['checks']:
            assert index[r['pattern']]['original']==r['sha256']
print('Verified',len(index),'portable files and the resources, placements and stimuli they represent.')

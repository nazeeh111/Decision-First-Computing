"""Offline consistency checks. No CAD, network, PDK or fresh solver run required."""
import csv,hashlib,sys,json,math,re,statistics
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from reproduce import ROOT,ALL,RADIO,ASIC,CHIP,ORIGINAL,RETIME,SOURCES
from report import resources,rows,get
from source_summary import summarize
from common import init,sha
from designs import config
from bank import Bank
from generate import generate
from retime import retimed,retimed_full
from bounded import bounded_pair
from stream import streamed

if not __debug__: raise RuntimeError('enable assertions')


def reproducible_rtl():
    for name in sorted(set(ALL+ORIGINAL+RETIME+['digits_q1'])):
        a,mode,q=config(name)
        if name=='boundpair': txt=bounded_pair(a)
        elif mode in ('fast','lift','rtmin'): txt=retimed(a,1 if mode=='rtmin' else q,mode=='lift')
        elif mode in ('rtgap','rtpair','rtsign'): txt=retimed_full(a,mode[2:])
        elif mode in CHIP: txt=streamed(a,mode)
        else: txt=generate(a,mode,q)
        assert txt==Path('rtl/'+name+'.v').read_text(),name
    # Independently reconstruct the spreading sequences in printed order.
    rows=[]
    for j in range(16):
        n=4*(j%8)
        seed=0xd9c3522e
        word=(((seed>>n)|(seed<<(32-n)))&0xffffffff)^(0x55555555 if j>=8 else 0)
        rows.append(f'{word:032b}')
    assert rows==get('specs/radio.json')['rows']
    assert sha('data/digits.csv.gz')=='09f66e6debdee2cd2b5ae59e0d6abbb73fc2b0e0185d2e1957e9ebb51e23aa22'
    capture=get('data/capture.json')
    assert capture['frames']==[125]*14 and sum(capture['psdu_symbols'])==3500
    for src in ('radio','digits','b8','b16'):
        book=get('results/'+src+'.json')
        assert sha('work/'+src+'/cases.txt')==book['cases_sha256']
        assert sum(r['n'] for r in book['groups'].values())==(897 if src=='digits' else 25973)
    print('Exact codebook, input files and generated RTL match')


def proofs():
    for name in ORIGINAL+RETIME+['pipe','boundpair','user_fold','user_fixed']:
        r=get('results/proof/'+name+'.json')
        assert r['status']=='PASS' and sha(r['spec'])==r['spec_sha256'] and sha(r['rtl'])==r['rtl_sha256'],name
        checker='verify'
        if name in RETIME: checker='retime'
        if name=='pipe': checker='pipeline'
        if name=='boundpair': checker='bounded'
        assert r['checker_sha256']==sha(f'proof/{checker}.py'),name
        if checker!='verify':
            base=dict(pipe='fixed',boundpair='rtmin',rtmin='q1',b8_fast='b8_fold',b16_fast='b16_fold').get(name,'fold')
            original=get('results/proof/'+base+'.json')
            assert r['prerequisite_rtl']==original['rtl_sha256']
            assert r['prerequisite_checker']==original['checker_sha256']
        if name in ('fold','fixed','fast','rtmin','pipe','lift','boundpair'):
            assert r['inputs_exponent']==384
        assert r['checks']['cut']['status']=='checked'
        for k,d in r['checks'].items():
            assert d['status'] in ('UNSAT','checked')
            if 'proof_lines' in d: assert any('SUCCESS!' in l for l in d['proof_lines'])
            # Check the exact proof queries as well as the source.
            folder=Path('work/proof')/name
            if 'harness_sha256' in d:
                assert sha(folder/(k+'.sv'))==d['harness_sha256'],(name,k)
            if 'smt_sha256' in d:
                assert sha(folder/(k+'.smt2'))==d['smt_sha256']
    for name in ('adaptive','demand','pipeline'):
        r=get(f'results/memory_proof/{name}.json')
        assert r['status']=='UNSAT' and 'SUCCESS!' in r['proof_lines'][-1]
        assert r['source_sha256']==sha(r['source']) and r['checker_sha256']==sha('proof/memory.py')
        assert r['harness_sha256']==sha(f'work/proof/memory/{name}.sv')
    sat=get('results/proof/tiny_miter.json')
    truth=get('results/proof/tiny_truth.json')
    assert sat['status']=='UNSAT' and truth['status']=='PASS' and truth['unknown_initial_state']
    assert truth['miter_sha256']==sat['miter_sha256']==sha('proof/tiny_miter.sv')
    assert all(d==sha(p) for p,d in sat['sources'].items())
    assert truth['assignments']==sat['inputs']==sum(truth['winner_counts'])==262144
    assert truth['checker_sha256']==sha('proof/exhaust.py')
    assert all(d['status']=='rejected' for d in get('results/negative.json').values())
    assert len(get('results/stale.json')['rejected'])==12
    assert get('results/spec_tests.json')['checked_prefixes']==4160
    for n,d in get('results/recheck.json')['independent_reexecution'].items():
        assert d['sha256']==sha('results/proof/'+n+'.json')
    print('All instance and memory checks, solver inputs, mutations and tiny truth table match')


def minimal():
    info=get('results/minimal/generation.json')
    p=get('results/minimal/proof.json')
    g=get('results/minimal/gates.json')
    m=get('results/minimal/mapping.json')
    assert p['status']==g['status']=='PASS' and p['sat']=='UNSAT'
    assert info['generator']==sha('examples/minimal/build.py') and p['checker']==sha('examples/minimal/check.py')
    assert g['test']==sha('examples/minimal/gates.py') and m['driver']==sha('examples/minimal/measure.py')
    assert p['spec']==info['spec']==sha('specs/tiny.json')
    assert p['source']==info['rtl']==sha('rtl/tiny_minimum.v')
    assert p['table']==info['rom']==sha('rtl/tiny_minimum.hex')
    assert p['inputs']==262144 and p['checked']==g['transitions']==3712
    assert p['classes']==[1,33,24] and len(info['states'])==58
    assert p['winner_counts']==get('results/proof/tiny_truth.json')['winner_counts']
    assert g['net']==m['measurements']['minimum']['net']
    assert g['answers']==p['stimulus']==sha('work/minimal/answers.hex')
    assert g['stim']==sha('work/minimal/vectors.hex') and g['tb']==sha('work/minimal/gates.sv')
    assert p['harness']==sha('work/minimal/control.sv') and p['testbench']==sha('work/minimal/all.sv')
    for k,r in m['measurements'].items():
        assert r['source']==sha(f'rtl/tiny_{k}.v')
    print('Exact six-bit state machine, 262144 transactions and three additional placements match')


def possibilities():
    p=get('results/possibility.json')
    assert p['status']=='PASS' and p['model']==sha('bench/possibility.py')
    rows=list(csv.DictReader(open('results/possibility.csv')))
    for key,book in p['data'].items():
        assert book['source']==sha('specs/'+key+'.json')
        assert book['cases']==sha('work/'+key+'/cases.txt')
        for name,d in book['groups'].items():
            seq=[r for r in rows if r['dataset']==key and r['group']==name]
            assert [int(x['planes_seen']) for x in seq]==list(range(get('specs/'+key+'.json')['bits']+1))
            assert all(float(a['possible_mean'])>=float(b['possible_mean']) for a,b in zip(seq,seq[1:]))
            assert float(seq[-1]['possible_mean'])==1
            for field,mean in [('need_next','mean_first'),('bucket_reads_next','mean_bucket')]:
                assert abs(sum(float(r[field]) for r in seq)-d[mean])<1e-6
    print('Favorable-corner counts, read schedules and monotonicity match')


def limits():
    a=get('results/states.json'); b=get('results/recount.json')
    assert a['spec']==b['spec']==sha('specs/radio.json')
    assert a['checker']==sha('proof/states.py') and b['checker']==sha('proof/recount.py')
    assert a['counter']==sha('proof/state_count.cpp') and b['kernel']==sha('proof/compatibility.cpp')
    assert b['reduced']==[[296932866,309729719],[149206432,156594728]]
    for key in ['bits','lower','upper','by_parity','status']: assert a[key]==b[key],key
    assert a['bits']==44 and 2**43<a['lower']<=a['upper']<2**44
    assert [x['classes'] for x in a['tiny']]==[1,37,28,4]
    assert get('results/limits.json')['adversary']['pair']==2
    assert get('results/limits.json')['adversary']['fold']==12
    print('Both independent state counts agree at 44 bits')


def simulations():
    for n in ALL+['digits_q1']:
        r=get(f'results/sim/rtl_{n}.json')
        assert r['artifact']==sha(f'rtl/{n}.v') and r['status']=='PASS'
        assert [k['stalls'] for k in r['checks']]==[False,True]
        assert sum(k['checked'] for k in r['checks'])==(693 if n in CHIP else 48 if n.startswith('digits_') else 1093)
    for n in ('fold','fast','fixed'):
        r=get(f'results/sim/gate_{n}.json')
        assert r['artifact']==get(f'results/chips/{n}/map.json')['sha256']
        assert r['status']=='PASS' and sum(d['checked'] for d in r['checks'])==693
    demo=get('results/demo.json')
    assert demo['sha256']==sha('demo/index.html') and demo['cases']==25973
    assert set(demo['counts'])=={'fast','rtmin','lift','boundpair'}
    assert demo['status']=='PASS' and demo['completions']>2000
    print('RTL, technology models and interactive demo evidence match')


def mapped():
    for name in ('fast','rtmin','boundpair'):
        e=get(f'results/equivalence/{name}.json')
        c=get(f'results/cones/{name}.json')
        m=get(f'results/chips/{name}/map.json')
        assert e['status']==c['status']=='PASS'
        assert e['source']==m['rtl']==sha(f'rtl/{name}.v')
        assert e['width']==m['ff'] and e['artifact']==m['sha256']
        assert e['checker']==sha('proof/mapped.py') and c['checker']==sha('tests/cones.py')
        assert e['proof']==sha(f'results/proof/{name}.json')
        assert 'Networks are equivalent' in e['result']
        for k,r in c['records'].items():
            assert r['blif']==e['stages'][k]['blif'] and not r['reachable_undriven']
            assert r['outputs']==e['outputs'] and r['inputs']==e['inputs']
    print('Mapped-transition checks and observed combinational cones match')


def check_csv(path,data):
    actual=list(csv.DictReader(open(path)))
    assert len(actual)==len(data),(path,len(actual),len(data))
    for i,(old,new) in enumerate(zip(actual,data),2):
        assert old.keys()==new.keys()
        for key,expected in new.items():
            if isinstance(expected,float):
                assert abs(float(old[key])-expected)<5.1e-8,(path,i,key,old[key],expected)
            else:
                assert str('' if expected is None else expected)==old[key],(path,i,key,old[key],expected)


def tables():
    area=[]; measures=[]
    for name in ALL:
        hw=resources(name,False)
        area.append(hw)
        measures.extend(rows(name,hw,False))
        for k in ['chips','libmap'] if name in ASIC else ['chips']:
            assert sha(f'work/activity/{k}/{name}/cells')==get(f'results/activity/{k}/{name}.json')['network_sha256']
    assert len(area)==29 and len(measures)==341 and sum(v['route_count'] for v in area)==73
    check_csv('results/area_timing.csv',area)
    check_csv('results/performance.csv',measures)
    cache=[summarize(n) for n in SOURCES]
    check_csv('results/resident.csv',cache)
    for name in ['pipe','fast','rtmin','boundpair']:
        clock=get('results/clock/'+name+'.json')
        assert clock['net']==get(f'results/chips/{name}/map.json')['sha256']
        assert min(clock['icetime'],clock['nextpnr'])>=clock['limit']
    primary={r['name']:r for r in measures if r['dataset']=='radio' and r['group']=='noise100'}
    for m in ('rtpair','boundpair'):
        assert round(primary[m]['reads_per_query']*3500)==8025
    assert round(primary['fast']['reads_per_query']*3500)==10576
    rate=lambda n: primary[n]['est_Mquery_s']
    print(f"29 designs, 341 workload rows, 6 memory systems, 95 placements. Bucket / pipeline {rate('fast')/rate('pipe'):.4f}x")


if __name__=='__main__':
    init()
    if not __debug__: raise RuntimeError('enable Python assertions')
    tests={f.__name__:f for f in (reproducible_rtl,proofs,minimal,possibilities,limits,simulations,mapped,tables)}
    for key in sys.argv[1:] or tests: tests[key]()
    print('PASS recorded evidence')

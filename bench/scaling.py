"""Compare complete synchronous systems and check the evidence used by the paper."""
import collections,csv,hashlib,math,json,sys
from pathlib import Path
from statistics import median
from visits import MODES,get,metadata,groups,schedule
from common import init,sha,save_json
from tagged_activity import identity
from system_pins import cut
from report import save
from supplier import cadence,test
from contexts import emit_text,DEPTH
from deep import grouping,render
from bank import Bank
from parallel import parallel

NAMES=['deep','wide','normalized','interleaved','refined','ordered']
LABELS=dict(deep='Deep pipeline',wide='Full-width pair',normalized='Direct minimum',
            interleaved='Bucket',refined='Refined',ordered='In order')
if not __debug__: raise RuntimeError('checks require assertions')


def verify_proof(name):
    item=get('results/proof/'+name+'.json')
    checks={'deep':['step'],'interleaved':['controller','ram'],'refined':['refinement','controller','ram'],
            'normalized':['controller','ram'],'wide':['partial','full_width','controller','ram'],
            'ordered':['storage'],'parallel':['step','counts','clock']}
    code={'deep':'deep','ordered':'order','parallel':'parallel'}.get(name,'contexts')
    assert item['mode']==name and item['status']=='PASS' and item['inputs_exponent']==384
    assert item['rtl_sha256']==sha('rtl/'+name+'.v') and item['spec_sha256']==sha('specs/radio.json')
    assert item['checker_sha256']==sha('proof/'+code+'.py')
    assert item['base' if name in ('deep','parallel') else 'proof_driver']==sha('proof/verify.py')
    assert set(item['checks'])==set(checks[name])
    for key,r in item['checks'].items():
        assert r['status']=='UNSAT' and r['engine']=='yosys sat'
        assert any('no model found: SUCCESS!' in l for l in r['proof_lines'])
        assert sha(Path('work/proof',name,key+'.sv'))==r['harness_sha256']
    if name=='ordered':
        assert item['tag_modulus']==64 and item['max_service_steps']==62
        assert item['checked_engine']==sha('rtl/refined.v')
    elif name=='deep':
        assert item['plan']==sha('results/deep/layout.json')
        assert item['prerequisite']==sha('results/proof/fixed.json') and item['delay']==8
    elif name=='parallel':
        assert item['layout']==sha('results/deep/layout.json')
        assert item['prior']==sha('results/proof/fast.json')
    else:
        assert item['contexts']==DEPTH[name]==MODES[name][0] and item['tag_modulus']==64
        assert set(item['uses'])=={'parallel','fast','boundpair'}
        for ref,d in item['uses'].items():assert d==sha('results/proof/'+ref+'.json')


def verify_sources():
    a=Bank.read('specs/radio.json')
    assert render(grouping(a))==Path('rtl/deep.v').read_text()
    assert parallel(a)==Path('rtl/parallel.v').read_text()
    assert json.loads(json.dumps(grouping(a)))==get('results/deep/layout.json')
    for n in MODES: assert emit_text(n)==Path('rtl',n+'.v').read_text()
    for name in NAMES+['parallel']:verify_proof(name)
    r=get('results/proof/refinement.json')
    assert r['checker']==sha('proof/refinement.py') and r['query']==sha('work/proof/refinement/nested.smt2')
    assert r['status']=='PASS' and r['nested']=='UNSAT' and r['premature_cut']=='SAT'
    assert r['finite_lane_checks']==260658
    for k in ['deep','interleaved','refined']:
        d=get('results/clock/'+k+'.json')
        mm=get('results/chips/deep/map.json')['sha256'] if k=='deep' else get('results/resident/'+k+'/map.json')['net']
        assert d['net']==mm and min(d['nextpnr'],d['icetime'])>=d['limit']
    import importlib.util
    filename=Path('examples/throughput/study.py')
    s=importlib.util.spec_from_file_location('deep_study',filename)
    study=importlib.util.module_from_spec(s);s.loader.exec_module(study)
    sim=get('results/deep/simulation.json')
    assert sim['sources']==study.identity() and sim['flushes']==8 and sim['tag']=='VERIFIED 1093 16307'
    for tech in ('chips','libmap'):
        d=get('results/deep/'+tech+'.json')
        assert d['status']=='PASS' and d['sources']==study.identity()
        assert d['mapping']==study.network(tech) and d['model']==sha('results/deep/'+tech+'.cells')
        assert d['answers']==25973 and d['edges']==311686
        assert sum(r['queries'] for r in d['groups'].values())==25973
        assert all(r['cycles']==12*r['queries'] for r in d['groups'].values())
    print('Nested normalization, all seven RTL extensions, wide baseline and timing checks match.',flush=True)


def quantile(vals,frac):
    return sorted(vals)[math.ceil(len(vals)*frac)-1]


def issue_times(name,bank):
    # For each group, model independent jobs on periodic contexts. Admission is
    # deterministic. A fully replenished schedule costs sum(P) ticks per lap.
    # The finite schedule idles a lane after its last assignment.
    depth=1 if name=='deep' else MODES[name][0]
    data=[]
    for label,qs in bank.items():
        # Four rotations of 3500 align the main group exactly. For any other
        # group repeat only enough to reach the next exact multiple of 16.
        count=len(qs)
        factor=16//math.gcd(count,16)
        jobs=qs*factor
        latency=[]; batch=[]; disorder=0; bypass=0; max_pending=0
        for i in range(0,len(jobs),16):
            items=jobs[i:i+16]
            if name=='deep':
                latency.extend([21]*16);batch.append(201)
                continue
            slots=list(range(depth))
            outputs=[]; launches=[]
            for j,(_,planes,_) in enumerate(items):
                start=min(slots)
                slot=slots.index(start)
                finish=start+depth*planes
                slots[slot]=finish
                launches.append(start)
                outputs.append(finish-1)
            if name=='ordered':
                for j in range(16):
                    outputs[j]=max(outputs[j]+2,outputs[j-1]+1 if j else 0)
            end=max(outputs)+1
            batch.append(end)
            latency.extend(t-s+1 for t,s in zip(outputs,launches))
            order=sorted(range(16),key=outputs.__getitem__)
            disorder+=int(order!=list(range(16)))
            bypass+=sum(t!=j for j,t in enumerate(order))
            max_pending=max(max_pending,max(sum(a<=t<=b for a,b in zip(launches,outputs)) for t in launches))
            if label=='noise100':
                # The independent edge generator and list scheduling must agree.
                ev=schedule(name,items)
                assert len(ev)==end
                assert [(t,w//16,w%16) for t,(_,w) in enumerate(ev) if w is not None]==[
                    (outputs[j],j,items[j][0]) for j in order]
        P=[x[1] for x in qs] if name!='deep' else [12]*count
        bound={'deep':21,'ordered':62}.get(name,depth*12)
        assert max(latency)<=bound
        data.append(dict(name=name,group=label,distinct=count,batches=len(batch),contexts=depth,
            planes=sum(P)/count,full=sum(v==12 for v in P),finite_ticks=sum(batch)/len(jobs),
            mean_latency=sum(latency)/len(jobs),p95_latency=quantile(latency,.95),
            p99_latency=quantile(latency,.99),max_latency=max(latency),latency_bound=bound,
            unordered_batches=disorder,displaced_returns=bypass,max_live=max_pending if name!='deep' else 2))
    return data


def verify_pins(name,steady,cold,total):
    out=Path('results/pins',name)
    m=get(out/'map.json');a=get(out/'activity.json')
    assert m['design']==sha('rtl/'+name+'.v')
    assert m['source']==hashlib.sha256(cut(name).encode()).hexdigest()
    assert a['mapping']==sha(out/'map.json') and a['cells']==m['model']==sha(out/'model.cells')
    assert a['source']==sha('bench/system_pins.py') and a['schedule']==sha('bench/visits.py')
    assert a['cases']==sha('work/radio/cases.txt') and a['status']=='PASS' and a['volume']==total
    assert a['simulator']==sha('bench/netsim.cpp')
    assert m['network_builder']==sha('bench/activity.py') and m['library_parser']==sha('bench/asic.py')
    lo,co,st=[a['periods'][key] for key in ['load','cold','steady']]
    assert lo['ticks']==12*total and lo['reads']==lo['answers']==0
    assert co['ticks']==cold['slots'] and co['answers']==total and co['reads']==cold['reads']
    assert st['ticks']==steady['slots'] and st['reads']==steady['reads']
    assert st['answers']==steady['answers']
    for r in (lo,co,st):
        assert r['edges']==2*r['ticks']*m['ff']
        assert math.isclose(r['pin_pJ'],0.5*1.1**2*(r['fF']+r['clock_fF'])/1000/total)
    return dict(mapped_um2=m['area'],pin_pJ_per_steady_volume=st['pin_pJ'],
                pin_pJ_per_loaded_query=lo['pin_pJ']+co['pin_pJ'])


def row(name,work):
    main=next(r for r in work if r['group']=='noise100')
    root=Path('results/resident',name)
    m=get(root/'map.json')
    rr=[get(root/f'route{i}.json') for i in (1,2,3)]
    assert all(r['net']==m['net'] and r['seed']==i and r['memory']==2 for i,r in enumerate(rr,1))
    assert len(set(r['lc'] for r in rr))==1
    f=[r['mhz'] for r in rr];freq=median(f)
    device=m['cells']
    assert device['SB_RAM40_4K']==2 and not device.get('SB_MAC16')
    assert m['core']==sha('rtl/'+name+'.v')
    ff=sum(v for k,v in device.items() if k.startswith('SB_DFF'))
    stats=get(root/'mapped.json')
    assert stats['status']=='PASS' and stats['net']==m['net'] and stats['clock_pins']==ff+4
    assert stats.get('distinct',stats.get('workload_queries'))==3500
    assert stats['batches']==875 and stats['copies']==4
    n=stats['batches']*16
    cold,steady,load=[stats['metrics'][k] for k in ['cold','steady','load']]
    assert n==cold['answers']==14000 and not cold['writes'] and not steady['writes']
    assert load['slots']==load['writes']==192*875 and not load['reads']
    assert steady['slots']==steady['reads']==round(n*main['planes'])
    assert cold['slots']==round(n*main['finite_ticks'])
    for item in stats['metrics'].values():
        assert item['clock_pin_edges']==2*(ff+4)*item['slots']
    sim=get(root/'test.json'); cap=get(root/'limited.json')
    assert sim['status']==cap['status']=='PASS' and cap['frequency']==freq and cap['cap']==30
    if name=='deep':
        assert m['source']==sim['source']==sha('rtl/resident.v') and sim['core']==m['core']
        assert sim['queries']==cap['queries']==208 and sim['bus_checked']
        assert sim['model']==sha('bench/source_test.py') and cap['model']==sha('bench/supplier.py')
        assert sim['stim']==cap['original'] and cap['core']==m['core']
        assert stats['cases']==sim['cases']==sha('work/radio/cases.txt')
        assert stats['model']==sha('bench/ebr.py') and stats['schedule']==sim['schedule']==sha('bench/resident.py')
        assert cold['reads']==201*875
        limited=cap['write_slots']
    else:
        assert stats['sources']==identity(name)
        assert stats['metrics']['stress']['answers']==25984 and stats['stress_queries']==25973
        assert cold['reads']==steady['reads']
        assert sim['sources']==cap['sources']==metadata(name)
        assert cap['answers']==208 and sim['wraps']>=13 and sim['stalls']>=1000
        assert sim['answers']>=13*80 and sim['load']==192
        limited=cap['load']
    assert limited==len(cadence(192,freq,30))
    pins=verify_pins(name,steady,cold,n)
    rate=freq/main['planes']
    mu=main['mean_latency']
    return dict(name=name,contexts=main['contexts'],ff=ff,lut=device['SB_LUT4'],carry=device['SB_CARRY'],
        bram=2,lc=rr[0]['lc'],min_MHz=min(f),median_MHz=freq,max_MHz=max(f),read_mean=main['planes'],
        compute_Mquery_s=rate,steady_window_returns=steady['answers'],steady_window_ticks=steady['slots'],
        measured_window_Mquery_s=freq*steady['answers']/steady['slots'],finite_slots=main['finite_ticks'],
        cold_reads=cold['reads']/n,finite_Mquery_s=freq/main['finite_ticks'],worst_saturated=freq/12,
        mean_ns=mu*1000/freq,p95_ns=main['p95_latency']*1000/freq,worst_ns=main['latency_bound']*1000/freq,
        unordered_batches=main['unordered_batches'],write_slots_30=limited,
        loaded_Mquery_s=freq/(12+main['finite_ticks']),at_30_Mquery_s=freq/(limited/16+main['finite_ticks']),
        steady_sinks_per_volume=steady['sink_toggles']/n,steady_clock_per_volume=steady['clock_pin_edges']/n,
        loaded_sinks=(cold['sink_toggles']+load['sink_toggles'])/n,
        loaded_clock=(cold['clock_pin_edges']+load['clock_pin_edges'])/n,**pins)


def tables():
    verify_sources()
    rows=[];freqs=[];distribution=[]
    for name in NAMES:
        cases=groups('refined' if name=='deep' else name)
        report=issue_times(name,cases)
        r=row(name,report); rows.append(r)
        f=r['median_MHz']
        for x in report:
            x['compute_Mquery_s']=f/x['planes']
            x['finite_Mquery_s']=f/x['finite_ticks']
            x['loaded_Mquery_s']=f/(12+x['finite_ticks'])
            x['at_30_Mquery_s']=f/(r['write_slots_30']/16+x['finite_ticks'])
            distribution.append(x)
        for cap in (5,10,20,30,40,50,60,70,80,90,100,110,120,130,140,150,160):
            slots=len(cadence(192,f,cap))
            freqs.append(dict(name=name,cap_Mwords_s=cap,ticks=slots,
                  integer_Mquery_s=f/(slots/16+r['finite_slots']),
                  continuous_Mquery_s=1/(12/min(f,cap)+r['finite_slots']/f)))
        print(name,*[round(r[k],4) for k in ['lc','median_MHz','compute_Mquery_s','finite_Mquery_s','loaded_Mquery_s',
              'at_30_Mquery_s','steady_sinks_per_volume','pin_pJ_per_steady_volume']],flush=True)
    assert len(rows)==6 and len(freqs)==102 and len(distribution)==78
    return {'systems':rows,'bandwidth':freqs,'latency':distribution}


def cap_deep():
    root=Path('results/resident/deep')
    f=median(get(root/f'route{i}.json')['mhz'] for i in (1,2,3))
    check=test('deep',f,30)
    save_json(root/'limited.json',dict(**check,frequency=f,model=sha('bench/supplier.py'),cap=30))


if __name__=='__main__':
    init()
    if sys.argv[1:]==['--cap-deep']:cap_deep()
    else:
        assert sys.argv[1:] in ([],['--verify'])
        for key,records in tables().items():
            name='results/'+key+'.csv'
            if sys.argv[1:]:
                stored=list(csv.DictReader(open(name)))
                assert len(stored)==len(records)
                for wanted,actual in zip(records,stored):
                    assert actual.keys()==wanted.keys()
                    for k,v in wanted.items():
                        if isinstance(v,float):assert abs(float(actual[k])-v)<5.1e-8,(name,k,v,actual[k])
                        else:assert str(v)==actual[k],(name,k,v,actual[k])
            else:save(name,records)
        print('PASS synchronous architectures and schedules')

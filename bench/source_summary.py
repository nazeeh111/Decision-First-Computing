"""Reconcile map, routing, source RTL, core stimuli and mapped on-chip memory."""
import argparse,statistics,math,json
from pathlib import Path
from resident import DESIGNS,paths
from report import get,save,validate_implementation
from common import init,sha


def summarize(name):
    source,core=paths(name)
    demand=core!=name
    root=Path('results/resident')/name
    meta=get(root/'map.json')
    test=get(root/'test.json')
    mw=get(root/'mapped.json')
    for r in (meta,test):
        assert r['source']==sha(source) and r['core']==sha('rtl/'+core+'.v')
    assert test['status']=='PASS' and test['queries']==208 and test['bus_checked']
    assert test['model']==sha('bench/source_test.py') and test['cases']==mw['cases']
    assert test['stimulus']==sha('bench/sim.py')
    assert test['schedule']==mw['schedule']==sha('bench/resident.py')
    assert mw['net']==meta['net'] and mw['model']==sha('bench/ebr.py')
    assert mw['cases']==get('results/radio.json')['cases_sha256']
    assert mw['stimulus']==sha('bench/sim.py') and mw['status']=='PASS'
    assert mw['distinct']==3500 and mw['copies']==4
    total=mw['batches']*mw['pages']
    assert total==mw['distinct']*mw['copies'] and mw['pages']==16
    cells=meta['cells']
    registers=sum(v for k,v in cells.items() if k.startswith('SB_DFF'))
    assert cells['SB_RAM40_4K']==2 and mw['clock_pins']==registers+4
    routes=[get(root/f'route{seed}.json') for seed in (1,2,3)]
    assert all(r['seed']==seed and r['net']==meta['net'] and r['memory']==2
               for seed,r in enumerate(routes,1))
    frequencies=[r['mhz'] for r in routes]
    freq=statistics.median(frequencies)
    linked={}
    for kind in ('chips','libmap'):
        r=get(f'results/activity/{kind}/{core}.json')
        validate_implementation(r)
        assert r['cases']==mw['cases'] and r['status']=='PASS' and not r['limit']
        m=get('results/chips/'+core+'/map.json') if kind=='chips' else get('results/libmap/'+core+'.json')
        assert r['net']==m['sha256' if kind=='chips' else 'net'] and m['rtl']==meta['core']
        linked[kind]=r
    ref=linked['libmap']['groups']['noise100']
    n=ref['n']
    assert n==mw['distinct']
    if name=='pipe':
        useful=slots=physical=12*n
        pins=(ref['signal_pj']+ref['clock_pj'])/n
    else:
        pr=get(root/'prefetch.json')
        assert pr['n']==n and pr['warmup']==1 and pr['model']==test['model']
        assert pr['cases']==mw['cases'] and pr['stimulus']==test['stimulus']
        assert pr['activity']==sha('bench/activity.py') and pr['code']==sha('bench/netsim.cpp')
        useful=ref['reads']
        slots=2*useful if demand else useful+n
        physical=pr['words']
        pins=pr['libmap']['core_pj']
        for k in linked:
            assert pr[k]['net']==linked[k]['net']
            assert pr[k]['cycles']==slots and pr[k]['useful']==useful
        assert useful<=physical<=min(useful+(0 if demand else n),12*n)
    cold,steady,load=[mw['metrics'][k] for k in ('cold','steady','load')]
    drain=4 if name=='pipe' else 1
    assert steady['slots']==4*slots and steady['reads']==4*physical
    assert cold['slots']==steady['slots']+drain*mw['batches']
    assert cold['reads']==steady['reads']+drain*mw['batches']
    assert steady['answers']==cold['answers']==total
    assert load['writes']==load['slots']==12*total
    assert not load['reads'] and not cold['writes'] and not steady['writes']
    assert all(r['clock_pin_edges']==2*mw['clock_pins']*r['slots'] for r in (steady,cold,load))
    max_slots=12 if name=='pipe' else 24 if demand else 13
    return dict(name=name,queries=n,lut=cells['SB_LUT4'],ff=registers,carry=cells['SB_CARRY'],
        bram=2,lc=statistics.median(r['lc'] for r in routes),mhz_min=min(frequencies),
        mhz_median=freq,mhz_max=max(frequencies),passes_40mhz=sum(f>=40 for f in frequencies),
        useful=useful/n,words=physical/n,slots=slots/n,est_Mquery_s=freq*n/slots,
        worst_slots=max_slots,worst_Mquery_s=freq/max_slots,
        core_only_pin_pJ=pins,steady_sink_toggles=steady['sink_toggles']/total,
        steady_net_toggles=steady['net_toggles']/total,steady_clock_edges=steady['clock_pin_edges']/total,
        load_writes=load['writes']/total,load_sink_toggles=load['sink_toggles']/total,
        cold_reads=cold['reads']/total,loaded_slots=(load['slots']+cold['slots'])/total,
        loaded_Mquery_s=freq*total/(load['slots']+cold['slots']),
        loaded_sink_toggles=(load['sink_toggles']+cold['sink_toggles'])/total,
        loaded_clock_edges=(load['clock_pin_edges']+cold['clock_pin_edges'])/total)


if __name__=='__main__':
    init()
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='*',help='subset for inspection only')
    names=p.parse_args().names
    rows=[summarize(name) for name in names or DESIGNS]
    for row in rows:
        print(row['name'],*[round(row[k],3) for k in
            ['lc','mhz_median','words','slots','est_Mquery_s','steady_sink_toggles',
             'loaded_Mquery_s','loaded_sink_toggles']])
    if not names:
        save('results/resident.csv',rows)

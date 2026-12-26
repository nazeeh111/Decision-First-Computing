"""Reduce checked evidence into tables. Fail closed on missing or stale records."""
import sys,json,csv,math,statistics,argparse
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from common import init,sha,save_json
from designs import config,PRIMARY
from sim import dataid,readcases,CHIP_IO
from asic import HASH

RADIO=PRIMARY+['fast','lift','rtmin','rtgap','rtpair','rtsign','stream','buffer','bufref','boundpair']
DIGITS=['digits_fold','digits_pair','digits_fixed']
WIDTHS=['b8_fixed','b8_fast','b16_fixed','b16_fast']
ASIC=[name for name in RADIO+DIGITS if name not in ('q2','q16')]


def get(p):
    return json.loads(Path(p).read_text())


def save(p,rows):
    with open(p,'w',newline='') as fd:
        writer=csv.DictWriter(fd,fieldnames=list(rows[0]))
        writer.writeheader()
        for row in rows:
            writer.writerow({key:(round(x,7) if isinstance(x,float) else x) for key,x in row.items()})


def values(hist):
    return [int(length) for length,count in hist.items() for _ in range(count)]


def validate_implementation(record):
    for key,path in [('code','bench/netsim.cpp'), ('model','bench/activity.py'),
                     ('trace_code','bench/sim.py')]:
        if record.get(key)!=sha(path):
            raise ValueError(f'stale or missing {key} — rerun bench/activity.py for {path}')


def resources(name,partial):
    a,mode,q=config(name)
    rt=Path('rtl',name+'.v')
    root=Path('results/chips')/name
    g=get(root/'map.json')
    assert g['rtl']==sha(rt),name
    seeds=[get(p) for p in sorted(root.glob('route*.json'))]
    assert all(s['net']==g['sha256'] for s in seeds)
    if not partial:
        assert [s['seed'] for s in seeds]==([1,2,3] if name in RADIO else [1]),name
    freq=[s['mhz'] for s in seeds]
    lc=[s['lc'] for s in seeds]
    d=dict(name=name,bits=a.b,columns=a.n,rows=a.k,lut4=g['lut'],ff=g['ff'],carry=g['carry'],
           ram=g['ram'],dsp=g['dsp'],logic_cells=statistics.median(lc) if lc else None,
           route_count=len(seeds),mhz_min=min(freq) if freq else None,
           mhz_median=statistics.median(freq) if freq else None,mhz_max=max(freq) if freq else None,
           passes_40mhz=sum(v>=40 for v in freq),area_um2=None,nangate_flops=None)
    area=Path('results/libmap/'+name+'.json')
    if area.exists() and name in ASIC:
        asa=get(area)
        assert asa['rtl']==g['rtl'] and asa['lib']==HASH
        d.update(area_um2=asa['area'],nangate_flops=asa['flops'])
    elif not partial:
        assert name not in ASIC,name
    return d


def rows(name,hw,partial):
    a,mode,q=config(name)
    src=dataid(name)
    book=get('results/'+src+'.json')
    chips=mode in CHIP_IO
    timing=hw['mhz_median']
    column=dict(rtgap='gap',rtpair='pair',rtmin='q1',rtsign='sign',
                fast='fold',lift='fold',buffer='fold',bufref='pipe',stream='fixed').get(mode,name.split('_')[-1])
    activities={}
    for kind in ['chips','libmap']:
        path=Path('results/activity',kind,name+'.json')
        if kind=='libmap' and name not in ASIC:
            continue
        if path.exists():
            record=get(path)
            assert record['cases']==book['cases_sha256'] and record['limit']==0 and record['status']=='PASS'
            validate_implementation(record)
            assert record['net']==(get('results/chips/'+name+'/map.json')['sha256'] if kind=='chips'
                                    else get('results/libmap/'+name+'.json')['net'])
            activities[kind]=record['groups']
        elif not partial:
            raise ValueError(f'missing {path}')
    if mode=='lift':
        import collections
        lifted=collections.defaultdict(collections.Counter)
        for gid,_,p,_ in readcases(name,0):
            lifted[gid][p]+=1
    for group,g in book['groups'].items():
        n=g['n']
        ps=values(lifted[g['group']] if mode=='lift' else g[column])
        assert len(ps)==n
        overhead=1
        delay=1
        worst=a.b+1
        if mode=='pipe':
            overhead=0
            delay=2+len(range(2,(a.k-1).bit_length(),2))
            worst=a.b
        elif mode=='fixed':
            overhead=0
            worst=a.b
        elif mode=='stream':
            overhead=0
            delay=3
            worst=32
            ps=[32]*n
        elif chips:
            overhead=delay=32+(1 if mode=='buffer' else 3)
            worst=a.b+overhead
        slots=sum(ps)+n*overhead
        reads=n*32 if chips else sum(ps)
        qb=12 if chips else a.n
        mean=slots/n
        latency=sum(ps)/n+delay
        p95=sorted(ps)[math.ceil(n*.95)-1]+delay
        hist_last=sum(v==a.b for v in ps) if mode!='stream' else n
        prefetch=reads if chips or mode in ('fixed','pipe') else sum(min(a.b,v+1) for v in ps)
        d=dict(name=name,dataset=src,group=group,queries=n,
               mean_planes=sum(ps)/n if mode!='stream' else None,external_word_bits=qb,
               reads_per_query=reads/n,bits_per_query=reads*qb/n,one_ahead_words=prefetch/n,
               mean_slots=mean,mean_inclusive_latency=latency,p95_inclusive_latency=p95,
               max_observed_slots=max(ps)+overhead,worst_slots=worst,
               fraction_all=hist_last/n,est_Mquery_s=timing/mean if timing else None,
               worst_Mquery_s=timing/worst if timing else None,
               est_latency_ns=1000*latency/timing if timing else None,
               fpga_net_toggles=None,fpga_sink_toggles=None,fpga_clock_edges=None,
               stdcell_signal_pJ=None,stdcell_clock_pJ=None,stdcell_pin_pJ=None,
               stdcell_pin_plus_1fF_pJ=None,stdcell_pin_plus_5fF_pJ=None)
        for kind,data in activities.items():
            trace=data[group]
            assert (trace['n'],trace['slots'],trace['reads'])==(n,slots,reads),(name,group,trace,slots,reads)
            if kind=='chips':
                d.update(fpga_net_toggles=trace['net_toggles']/n,fpga_sink_toggles=trace['sink_toggles']/n,
                         fpga_clock_edges=trace['clock_pin_edges']/n)
                assert trace['clock_pin_edges']==2*slots*hw['ff']
            else:
                assert trace['clock_pin_edges']==2*slots*hw['nangate_flops']
                val=(trace['signal_pj']+trace['clock_pj'])/n
                slope=.5*1.10**2*(trace['sink_toggles']+trace['clock_pin_edges'])/(n*1000)
                d.update(stdcell_signal_pJ=trace['signal_pj']/n,stdcell_clock_pJ=trace['clock_pj']/n,
                         stdcell_pin_pJ=val,stdcell_pin_plus_1fF_pJ=val+slope,stdcell_pin_plus_5fF_pJ=val+5*slope)
        yield d


def run_report(partial=False):
    metrics=[]; area=[]
    for n in RADIO+DIGITS+WIDTHS:
        if partial and not Path('results/chips',n,'map.json').exists():
            continue
        h=resources(n,partial)
        area.append(h)
        metrics.extend(rows(n,h,partial))
    out='work/' if partial else 'results/'
    save(out+'area_timing.csv',area)
    save(out+'performance.csv',metrics)
    print('checked',len(area),'designs and',len(metrics),'workload rows')
    for m in metrics:
        if m['group'] in ('noise100','digits'):
            print(m['name'],*[round(m[k],3) if m[k]!=None else '-' for k in ['mean_slots','est_Mquery_s','stdcell_pin_pJ']])

if __name__=='__main__':
    init()
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--partial',action='store_true')
    run_report(p.parse_args().partial)

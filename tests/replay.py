"""Replay the packed Boolean networks on the retained vectors. No CAD or PDK required."""
import argparse,collections,math,os,sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'bench'))
from report import get,validate_implementation,RADIO,DIGITS,WIDTHS,ASIC
from sim import warm_trace,dataid
from common import init,run,save_json,sha


def verify(name,kind):
    stats=get(f'results/activity/{kind}/{name}.json')
    validate_implementation(stats)
    assert stats['status']=='PASS' and stats['limit']==0
    tables=Path('work/activity',kind,name,'cells')
    assert sha(tables)==stats['network_sha256']
    summary=get('results/'+dataid(name)+'.json')
    assert stats['cases']==summary['cases_sha256']
    human={g['group']:label for label,g in summary['groups'].items()}
    stimulus=Path('work/replay')/(name+'.txt')
    if not stimulus.is_file() or sha(stimulus)!=stats['trace_sha256']:
        warm_trace(name,0,stimulus)
    assert sha(stimulus)==stats['trace_sha256']
    log=Path('work/replay')/(kind+'_'+name+'.log')
    run(['work/replay/evaluate',tables,stimulus],log,timeout=3600)
    lines=log.read_text().splitlines()
    assert lines[-1].split()==['PASS',str(stats['edges']),str(stats['answers'])]
    seen=set()
    for line in lines[:-1]:
        g,c,r,n,s,k,load,clock=line.split()
        key=human[int(g)]
        assert key not in seen
        seen.add(key)
        row=stats['groups'][key]
        fields=['slots','reads','net_toggles','sink_toggles','clock_pin_edges']
        assert list(map(int,(c,r,n,s,k)))==[row[f] for f in fields]
        if kind=='libmap':
            assert float(load)==row['signal_ff_transitions'] and float(clock)==row['clock_ff_transitions']
            assert math.isclose(.5*1.1**2*float(load)/1000,row['signal_pj'])
            assert math.isclose(.5*1.1**2*float(clock)/1000,row['clock_pj'])
        else:
            assert not float(load) and not float(clock)
    assert seen==set(stats['groups'])
    print(name,kind,stats['answers'],'decisions and all transition counts match',flush=True)
    return stats['answers']


if __name__=='__main__':
    if not __debug__: raise RuntimeError('assertions required')
    init()
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='*',help='by default replay the two adaptive cores and the pipeline')
    p.add_argument('--all',action='store_true')
    a=p.parse_args()
    root=Path('work/replay')
    root.mkdir(exist_ok=True)
    run([os.environ.get('CXX','c++'),'-std=c++17','-O3','bench/netsim.cpp','-o',root/'evaluate'],root/'compile.log')
    names=RADIO+DIGITS+WIDTHS if a.all else a.names or ['fast','boundpair','pipe']
    records={}
    for n in names:
        assert n in RADIO+DIGITS+WIDTHS
        for kind in (['chips','libmap'] if n in ASIC else ['chips']):
            records[kind+'/'+n]=verify(n,kind)
    save_json(root/'summary.json',dict(status='PASS',networks=records,replay=sha(__file__)))

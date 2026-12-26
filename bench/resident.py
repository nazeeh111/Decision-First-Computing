"""Physical implementation of synchronous 16-page on-chip memory + engine."""
import sys,json,collections,argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from sim import readcases
from common import init,run,save_json,sha,ivl,jobs

DESIGNS=['pipe','rtpair','boundpair','rtmin','fast','demand_fast']


# Response latency in clocks after accepting the last plane.
FIXED_DELAY={'pipe':3, 'deep':8}


def paths(name):
    if name.startswith('demand_'):
        return 'rtl/demand.v',name[7:]
    return 'rtl/resident.v',name



def build(name):
    root=Path('work/source')/name
    root.mkdir(parents=True,exist_ok=True)
    net=root/'net.json'
    source,core=paths(name)
    fixed=int(name in FIXED_DELAY)
    y=f'read_verilog rtl/{core}.v {source}; chparam -set FIXED {fixed} resident; synth_ice40 -top resident -json {net}; check -assert; stat'
    sec=run(['yosys','-Q','-p',y],root/'syn.log',timeout=2400)
    m=json.loads(net.read_text())['modules']['resident']
    cells=collections.Counter(c['type'] for c in m['cells'].values() if c['type']!='$scopeinfo')
    assert sum(v for k,v in cells.items() if k.startswith('SB_RAM'))==2,cells
    result={'source':sha(source),'core':sha(f'rtl/{core}.v'),'net':sha(net),'cells':cells,
            'command':y,'seconds':sec}
    save_json('results/resident/'+name+'/map.json',result)
    print(name,'synth',sec,cells,flush=True)


def route(task):
    name,seed=task
    root=Path('work/source')/name
    net=root/'net.json'
    report=root/f'pnr{seed}.json'
    cmd=['nextpnr-ice40','--hx8k','--package','ct256','--freq','40','--timing-allow-fail',
         '--seed',str(seed),'--json',str(net),'--report',str(report)]
    sec=run(cmd,root/f'pnr{seed}.log',timeout=3600)
    r=json.loads(report.read_text())
    assert len(r['fmax'])==1
    freq=next(iter(r['fmax'].values()))['achieved']
    result=dict(net=sha(net),command=cmd,seed=seed,seconds=sec,mhz=freq,report=sha(report),
                lc=r['utilization']['ICESTORM_LC']['used'],memory=r['utilization']['ICESTORM_RAM']['used'])
    assert result['memory']==2
    save_json('results/resident/'+name+f'/route{seed}.json',result)
    print(name,seed,freq,result['lc'],flush=True)


if __name__=='__main__':
    init()
    p=argparse.ArgumentParser()
    p.add_argument('names',nargs='*',default=DESIGNS)
    p.add_argument('--seeds',type=int,default=3)
    p.add_argument('--route-only',action='store_true')
    a=p.parse_args()
    with ThreadPoolExecutor(max_workers=jobs()) as pool:
        if not a.route_only:
            list(pool.map(build,a.names))
        list(pool.map(route,[(n,s) for s in range(1,a.seeds+1) for n in a.names]))

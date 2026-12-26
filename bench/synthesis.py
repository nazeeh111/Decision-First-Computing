"""Map whole designs, then pack, place and route the same netlist under each seed."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from statistics import median
import sys, argparse, json, subprocess, time
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from common import init, run, save_json, sha, ENV, jobs
from designs import emit, config, PRIMARY, TRANSFER, WIDTHS


def frozen(p, fields, other):
    # Resume only if inputs and previously produced artifact have not changed.
    if p.is_file() and other.is_file():
        d=json.loads(p.read_text())
        if all(d.get(k)==v for k,v in fields.items()) and d['sha256']==sha(other):
            return d


def synth(name):
    rtl=emit(name)
    root=Path('work/chips')/name
    root.mkdir(exist_ok=True,parents=True)
    net=root/'net.json'
    proof=Path('results/chips')/name/'map.json'
    cmd=f'read_verilog {rtl}; synth_ice40 -top core -json {net}; check -assert; stat'
    fields={'rtl':sha(rtl),'yosys':yver,'command':cmd}
    cached=frozen(proof,fields,net)
    if cached:
        return cached
    sec=run(['yosys','-Q','-p',cmd],root/'yosys.log')
    cells=Counter(node['type'] for node in json.loads(net.read_text())['modules']['core']['cells'].values())
    resource={t:n for t,n in cells.items() if t!='$scopeinfo'}
    stats=dict(lut=cells['SB_LUT4'],ff=sum(n for t,n in cells.items() if t.startswith('SB_DFF')),
               carry=cells['SB_CARRY'],ram=sum(n for t,n in cells.items() if 'RAM' in t),
               dsp=cells['SB_MAC16'])
    d=dict(fields, **stats, cells=resource,sha256=sha(net),seconds=sec)
    save_json(proof,d)
    print(name,stats,sec,flush=True)
    return d


def route(spec):
    name,seed=spec
    root=Path('work/chips')/name
    net=root/'net.json'
    rep=root/f'route{seed}.json'
    proof=Path('results/chips')/name/f'route{seed}.json'
    cmd=['nextpnr-ice40','--hx8k','--package','ct256','--freq','40','--timing-allow-fail',
         '--seed',str(seed),'--json',str(net),'--report',str(rep)]
    fields={'net':sha(net),'nextpnr':nver,'command':' '.join(cmd),'seed':seed}
    cached=frozen(proof,fields,rep)
    if cached:
        return cached
    sec=run(cmd,root/f'route{seed}.log',timeout=3600)
    r=json.loads(rep.read_text())
    fmax=list(r['fmax'].values())
    if len(fmax)!=1 or fmax[0]['achieved']<=0:
        raise ValueError(fmax)
    d=dict(fields,sha256=sha(rep),seconds=sec,mhz=fmax[0]['achieved'],
           lc=r['utilization']['ICESTORM_LC']['used'],utilization=r['utilization'])
    save_json(proof,d)
    print(name,seed,round(d['mhz'],2),'MHz',d['lc'],'LC',sec,flush=True)
    return d


if __name__=='__main__':
    init()
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='*',default=PRIMARY+TRANSFER+WIDTHS)
    p.add_argument('--seeds',type=int,default=3)
    args=p.parse_args()
    yver=subprocess.check_output(['yosys','-V'],env=ENV,text=True).strip()
    nver=subprocess.check_output(['nextpnr-ice40','--version'],env=ENV,stderr=subprocess.STDOUT,text=True).strip()
    with ThreadPoolExecutor(max_workers=jobs()) as pool:
        list(pool.map(synth,args.names))
        list(pool.map(route,[(name,i) for i in range(1,args.seeds+1) for name in args.names]))

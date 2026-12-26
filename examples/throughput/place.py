"""Build the complete memory, controller, tags and datapath for each schedule."""
from pathlib import Path
import sys,json,subprocess,collections
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'bench'))
from resident import route
from common import init,save_json,sha,run,jobs,ENV
from contexts import DEPTH,emit


def build(name):
    rtl=emit(name)
    root=Path('work/source',name)
    root.mkdir(parents=True,exist_ok=True)
    net=root/'net.json'
    y=f'read_verilog {rtl}; synth_ice40 -top resident -json {net}; check -assert; stat'
    tool=subprocess.check_output(['yosys','-V'],env=ENV,text=True).strip()
    version=subprocess.check_output(['nextpnr-ice40','--version'],env=ENV,stderr=subprocess.STDOUT,text=True).strip()
    meta=Path('results/resident',name,'map.json')
    if net.is_file() and meta.is_file():
        old=json.loads(meta.read_text())
        if (old['core'],old['net'],old['command'],old['yosys'],old['pnr'])==(sha(rtl),sha(net),y,tool,version):
            print(name,'verified previous mapping',flush=True)
            return
    sec=run(['yosys','-Q','-p',y],root/'syn.log',timeout=2700)
    m=json.loads(net.read_text())['modules']['resident']
    cells=collections.Counter(c['type'] for c in m['cells'].values() if c['type']!='$scopeinfo')
    assert cells['SB_RAM40_4K']==2 and not cells['SB_MAC16']
    save_json(meta,dict(core=sha(rtl),net=sha(net),cells=cells,command=y,seconds=sec,yosys=tool,pnr=version))
    print(name,sec,cells,flush=True)


def measured(task):
    name,seed=task
    base=Path('results/resident',name)
    root=Path('work/source',name)
    data=base/f'route{seed}.json'
    pnr=root/f'pnr{seed}.json'
    if pnr.is_file() and data.is_file():
        d=json.loads(data.read_text())
        if (d['net'],d['seed'],d['report'])==(sha(root/'net.json'),seed,sha(pnr)):
            assert d['command']==['nextpnr-ice40','--hx8k','--package','ct256','--freq','40','--timing-allow-fail',
                '--seed',str(seed),'--json',str(root/'net.json'),'--report',str(pnr)]
            print(name,seed,'verified previous placement',flush=True)
            return
    route(task)


if __name__=='__main__':
    init()
    names=sys.argv[1:] or list(DEPTH)
    assert set(names)<=set(DEPTH)
    with ThreadPoolExecutor(max_workers=jobs()) as pool:
        list(pool.map(build,names))
        list(pool.map(measured,[(name,i) for i in range(1,4) for name in names]))

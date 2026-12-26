"""Second technology view: Nangate45 combinational mapping and DFFs, no layout."""
from pathlib import Path
import sys, re, json, argparse, subprocess
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from common import init, run, sha, save_json, ENV, jobs
from designs import emit

LIB=Path("work/typ.lib")
HASH="8d540a4d4cf6d09d27c87ad067857a9c0c2eeb023ab7a56e058cd3113db4e9b1"
DEFAULT=['fast','fold','fixed','sign','pipe','gap','interval','pair','plain','q1','q8']


def library():
    if not LIB.is_file() or sha(LIB)!=HASH:
        raise ValueError('Need the pinned Nangate45 typical library in work/typ.lib (see README)')
    raw=LIB.read_text()
    assert re.search(r'capacitive_load_unit\s*\(1,ff\)',raw)
    assert re.search(r'nom_voltage\s*:\s*1\.10;',raw)
    units={}
    def field(name,data):
        val=re.search(r'(?m)^\s*'+name+r'\s*:\s*([^;]+);',data)
        return val.group(1).strip(' "') if val else None
    for c in re.split(r'(?m)^  cell \(',raw)[1:]:
        name=c.split(')',1)[0]
        u={'area':float(field('area',c)), 'loads':{},'outputs':{}}
        for p in re.split(r'(?m)^\tpin \(',c)[1:]:
            pin=p.split(')',1)[0]
            if field('direction',p)=='input' and field('capacitance',p):
                u['loads'][pin]=float(field('capacitance',p))
            if field('direction',p)=='output':
                u['outputs'][pin]=field('function',p)
        units[name]=u
    assert units['DFF_X1']['loads']['D']==1.14029
    assert units['NAND2_X1']['outputs']['ZN']=='!(A1 & A2)'
    return units


def map_one(name):
    rtl=emit(name)
    root=Path('work/libmap')/name
    root.mkdir(exist_ok=True,parents=True)
    net=root/'net.json'
    result=Path('results/libmap')/(name+'.json')
    cmd=(f'read_verilog {rtl}; synth -top core -flatten -noabc; dfflibmap -liberty {LIB}; '
         f'abc -liberty {LIB} -script +strash;dc2;&get,-n;&nf;&put; clean; stat -liberty {LIB}; write_json {net}')
    if result.exists() and net.exists():
        d=json.loads(result.read_text())
        if (sha(rtl),sha(net),yver,HASH,cmd)==tuple(d[key] for key in ('rtl','net','yosys','lib','command')):
            return
    sec=run(['yosys','-Q','-p',cmd],root/'map.log',timeout=1800)
    cells=Counter(c['type'] for c in json.loads(net.read_text())['modules']['core']['cells'].values()
                  if c['type']!='$scopeinfo')
    area=sum(count*lib[key]['area'] for key,count in cells.items())
    val=float(re.search(r'Chip area for module .*?: ([0-9.]+)',(root/'map.log').read_text()).group(1))
    assert abs(area-val)<1e-4
    d=dict(rtl=sha(rtl),net=sha(net),yosys=yver,lib=HASH,area=round(area,6),cells=cells,
           flops=cells['DFF_X1'],seconds=sec,command=cmd)
    save_json(result,d)
    print(name,d['area'],d['flops'],sec,flush=True)


if __name__=='__main__':
    init()
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='*',default=DEFAULT)
    args=p.parse_args()
    yver=subprocess.check_output(['yosys','-V'],env=ENV,text=True).strip()
    lib=library()
    with ThreadPoolExecutor(max_workers=jobs()) as pool:
        list(pool.map(map_one,args.names))

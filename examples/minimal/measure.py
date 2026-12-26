"""Single-seed physical comparison for the small state-limit demonstration."""
import collections,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'src'))
from common import init,run,save_json,sha
init()
records={}
for suffix in ['minimum','fixed','fold']:
    base=Path('work/minimal')/suffix
    base.mkdir(exist_ok=True,parents=True)
    rtl=Path('rtl/tiny_'+suffix+'.v')
    net=base/'net.json'
    y=f'read_verilog {rtl}; synth_ice40 -top core -json {net}; check -assert; stat'
    sec=run(['yosys','-Q','-p',y],base/'synthesis.log',timeout=2400)
    cells=collections.Counter(c['type'] for c in json.loads(net.read_text())['modules']['core']['cells'].values()
                            if c['type']!='$scopeinfo')
    print(suffix,cells,flush=True)
    report=base/'route.json'
    cmd=['nextpnr-ice40','--hx8k','--package','ct256','--freq','40','--timing-allow-fail',
         '--seed','1','--json',str(net),'--report',str(report)]
    tm=run(cmd,base/'pnr.log',timeout=2400)
    r=json.loads(report.read_text())
    assert len(r['fmax'])==1
    f=next(iter(r['fmax'].values()))['achieved']
    rec=dict(source=sha(rtl),table=sha('rtl/tiny_minimum.hex') if suffix=='minimum' else None,
        net=sha(net),route=sha(report),map_command=y,placement_command=cmd,cells=cells,
        mapping_s=sec,routing_s=tm,mhz=f,lc=r['utilization']['ICESTORM_LC']['used'],
        ram=r['utilization']['ICESTORM_RAM']['used'])
    print(suffix,f,'MHz',rec['lc'],'LC',rec['ram'],'RAM',flush=True)
    records[suffix]=rec
save_json('results/minimal/mapping.json',dict(driver=sha(__file__),measurements=records))

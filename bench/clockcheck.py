"""Constraint check on fresh placements. No --timing-allow-fail and no board claims."""
import sys, json, re
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from common import init,sha,run,save_json
init()
root=Path('work/clock')
root.mkdir(exist_ok=True)
targets={'fast':32,'pipe':48,'rtmin':24,'boundpair':24}
for name in sys.argv[1:] or targets:
    extra_targets={'deep':120,'interleaved':48,'refined':48}
    limit=(targets|extra_targets)[name]
    if name in ('interleaved','refined'):
        net=Path('work/source')/name/'net.json'
        assert sha(net)==json.loads(Path('results/resident',name,'map.json').read_text())['net']
    else:
        net=Path('work/chips')/name/'net.json'
        assert sha(net)==json.loads(Path('results/chips',name,'map.json').read_text())['sha256']
    asc=root/(name+'.asc')
    rep=root/(name+'.json')
    cmd=['nextpnr-ice40','--hx8k','--package','ct256','--seed','11','--freq',str(limit),
         '--json',str(net),'--asc',str(asc),'--report',str(rep)]
    sec=run(cmd,root/(name+'.pnr.log'),timeout=3600)
    data=json.loads(rep.read_text())
    freq=next(iter(data['fmax'].values()))
    assert freq['achieved']>=freq['constraint']==limit
    extra=['icetime','-d','hx8k','-i','-m','-t','-r',str(root/(name+'.rpt')),str(asc)]
    run(extra,root/(name+'.ice.log'))
    res=(root/(name+'.ice.log')).read_text()+'\n'+(root/(name+'.rpt')).read_text()
    match=re.search(r'([\d.]+)\s*ns\s*\(([\d.]+)\s*MHz\)',res,re.I)
    if not match:
        raise ValueError(res[:300])
    ice=float(match.group(2))
    print(name,limit,freq['achieved'],ice,flush=True)
    save_json('results/clock/'+name+'.json',dict(net=sha(net),command=cmd,check=extra,
              asc=sha(asc),seconds=sec,limit=limit,nextpnr=freq['achieved'],icetime=ice,
              critical_paths=[dict(start=p['from'],end=p['to'],ns=sum(el['delay'] for el in p['path']))
                              for p in data['critical_paths']]))

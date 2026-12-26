"""Controller and datapath pin charging for a memory cut.

Keep the entire control logic, including the ordering array where present.
Drive the registered RAM output with the exact issued address trace. Exclude
the two block memories, external sinks, wires, internal cell energy and leakage.
"""
import argparse,collections,json,sys,re,subprocess,os,math
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from visits import get,groups,schedule,init,sha,save_json,run
from asic import LIB,HASH,library
from activity import to_network
from common import ENV,jobs

NAMES=['deep','interleaved','refined','ordered','normalized','wide']
if not __debug__: raise RuntimeError('checks require assertions')


def cut(name):
    # Use the existing zero-delay simulator interface. Its valid input is step.
    # Its word contains the loop flag above the 32-bit synchronous RAM data.
    # Its ready output is the read strobe. The returned index carries any tag.
    deep=name=='deep'
    text=Path('rtl/'+name+'.v').read_text()
    if deep:text+='\n'+Path('rtl/resident.v').read_text()
    assert text.count('module core(')==text.count('module resident')==1
    src=text.replace('module core(','module engine_logic(')
    prefix,tail=src.split('module resident',1)
    sig=f"""module core(input clk, input rst, input valid, input [32:0] word,
    output ready, output [7:0] addr, output done, output [{3 if deep else 9}:0] winner);
  wire step=valid;
  wire looping=word[32];
  wire [31:0] response=word[31:0];
  wire [3:0] decision;
  wire [5:0] tag;
  assign winner="""+('decision;\n' if deep else '{tag,decision};\n')
    body=tail.split('  reg [31:0] word;\n',1)[1]
    assert body.count('    if (rst && wr) ram[waddr] <= wdata;')==1
    assert body.count('    if (read) word <= ram[request];')==1
    body=body.replace('    if (rst && wr) ram[waddr] <= wdata;\n','')
    body=body.replace('    if (read) word <= ram[request];\n','')
    body=body.replace('  always @(posedge clk) begin\n  end\n','')
    assert body.count('core engine(')==1
    body=body.replace('core engine(','engine_logic engine(')
    if deep:
        sig+='  localparam FIXED=1;\n'
        body=re.sub(r'\b(ready|valid|addr)\b',r'engine_\1',body)
    body=re.sub(r'\bword\b','response',body)
    body=re.sub(r'\bwinner\b','decision',body)
    body=body.replace('endmodule','  assign ready=read;\n  assign addr=request;\nendmodule',1)
    assert 'ram[' not in body
    return prefix+sig+body


def mapped(name,lib,version):
    root=Path('work/pins',name)
    root.mkdir(parents=True,exist_ok=True)
    source=root/'controller.v'
    net=root/'net.json'
    content=cut(name)
    if not source.exists() or source.read_text()!=content:source.write_text(content)
    out=Path('results/pins',name)
    out.mkdir(parents=True,exist_ok=True)
    model=out/'model.cells'
    cmd=(f'read_verilog {source}; synth -top core -flatten -noabc; dfflibmap -liberty {LIB}; '
         f'abc -liberty {LIB} -script +strash;dc2;&get,-n;&nf;&put; clean; stat -liberty {LIB}; write_json {net}')
    note=out/'map.json'
    base=dict(design=sha('rtl/'+name+'.v'),source=sha(source),lib=HASH,command=cmd,tool=version,
              network_builder=sha('bench/activity.py'),library_parser=sha('bench/asic.py'))
    if note.exists() and net.exists() and model.exists():
        old=get(note)
        if all(old.get(k)==v for k,v in base.items()) and old['net']==sha(net) and old['model']==sha(model):
            print('verified map',name,flush=True)
            return
    seconds=run(['yosys','-Q','-p',cmd],root/'mapping.log',timeout=3000)
    cells=collections.Counter(c['type'] for c in get(net)['modules']['core']['cells'].values() if c['type']!='$scopeinfo')
    area=sum(lib[key]['area']*count for key,count in cells.items())
    listed=float(re.search(r'Chip area for module .*?: ([0-9.]+)',(root/'mapping.log').read_text()).group(1))
    assert abs(area-listed)<1e-4
    ng,nf=to_network(net,lib,model)
    assert nf==cells['DFF_X1'] and nf+ng==sum(cells.values())
    save_json(note,dict(**base,model=sha(model),net=sha(net),area=round(area,6),ff=nf,
                        logic=ng,cells=cells,seconds=seconds))
    print(name,nf,'FF',ng,'gates',round(area,3),'um2',flush=True)


def fixed(batch,loop):
    D=8
    # The pipeline takes its first plane at t=1. Its last valid arrives
    # eight boundaries after plane 11. A wrap read occurs on every drain edge.
    events=[]
    for t in range((384 if loop else 192)+D+1):
        u=t-12-D
        ans=batch[(u//12)%16][0] if u>=0 and u%12==0 else None
        events.append((t//12%16*16+t%12,ans))
    return events


def stimulus(name,stim):
    cases=groups('refined' if name=='deep' else name)['noise100']*4
    batches=[cases[i:i+16] for i in range(0,len(cases),16)]
    assert len(batches)==875
    ticks=answers=0
    held=0
    counts=[collections.Counter() for _ in range(3)]
    with stim.open('w') as stream:
        def issue(g,r,loop,addr=None,y=None):
            nonlocal ticks,answers
            ticks+=1;answers+=int(y is not None)
            data=held+(int(loop)<<32)
            stream.write(f'{g} {r} 1 {data:x} {int(addr is not None)} {addr or 0} {int(y is not None)} {y or 0}\n')
            if g>=0:
                counts[g]['ticks']+=1
                counts[g]['reads']+=int(addr is not None)
                counts[g]['answers']+=int(y is not None)
        for loop in (False,True):
            for batch in batches:
                for _ in range(1 if loop else 192):issue(-1 if loop else 0,1,loop)
                if name=='deep':
                    events=fixed(batch,loop)
                    skip=201
                else:
                    skip=sum(w[1] for w in batch)
                    events=schedule(name,batch,2*skip if loop else 0)
                for t,(addr,y) in enumerate(events):
                    issue((-1 if t<skip else 2) if loop else 1,0,loop,addr,y)
                    if addr is not None:held=batch[addr//16][2][addr%16]
        issue(-1,1,False)
    assert counts[0]['ticks']==875*192 and counts[1]['answers']==14000
    return counts,ticks,answers


def measure(name,replay,exe):
    root=Path('work/pins',name)
    root.mkdir(parents=True,exist_ok=True)
    out=Path('results/pins',name)
    info=get(out/'map.json')
    model=out/'model.cells'
    assert sha(model)==info['model'] and info['source']==__import__('hashlib').sha256(cut(name).encode()).hexdigest()
    stim=root/'stim.txt'
    counts,ticks,answers=stimulus(name,stim)
    log=root/'activity.log'
    seconds=run([exe,model,stim],log,timeout=5400)
    rows=log.read_text().splitlines()
    assert rows[-1]==f'PASS {ticks} {answers}'
    totals=[collections.Counter() for _ in range(3)]
    for row in rows[:-1]:
        g,c,r,t,s,k,load,clock=row.split()
        value=totals[int(g)]
        value.update(ticks=int(c),reads=int(r),nets=int(t),sinks=int(s),edges=int(k),fF=float(load),clock_fF=float(clock))
    for acc,expected in zip(totals,counts):
        assert all(acc[x]==expected[x] for x in ('ticks','reads'))
        assert acc['edges']==2*info['ff']*acc['ticks']
        acc['answers']=expected['answers']
        acc['pin_pJ']=(acc['fF']+acc['clock_fF'])*0.5*1.1**2/1000/14000
    stats=dict(status='PASS',epochs=875,volume=14000,periods=dict(zip(('load','cold','steady'),totals)),
               ticks=ticks,answers=answers,inputs=sha(stim),mapping=sha(out/'map.json'),cells=sha(model),
               source=sha(__file__),schedule=sha('bench/visits.py'),simulator=sha('bench/netsim.cpp'),
               cases=sha('work/radio/cases.txt'))
    path=out/'activity.json'
    if replay:
        original=get(path);del original['seconds']
        assert stats==original
    else:save_json(path,dict(stats,seconds=seconds))
    print(name,answers,'pin pJ per 16-page volume / 16',*[round(w['pin_pJ'],3) for w in totals],flush=True)


if __name__=='__main__':
    init()
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('operation',choices=['map','measure','replay'])
    p.add_argument('names',nargs='*')
    a=p.parse_args()
    names=a.names or NAMES
    assert set(names)<=set(NAMES)
    with ThreadPoolExecutor(max_workers=jobs()) as pool:
        if a.operation=='map':
            lib=library()
            version=subprocess.check_output(['yosys','-V'],env=ENV,text=True).strip()
            list(pool.map(lambda n:mapped(n,lib,version),names))
        else:
            root=Path('work/pins');root.mkdir(exist_ok=True)
            exe=root/'evaluate'
            run([os.environ.get('CXX','c++'),'-std=c++17','-O3','bench/netsim.cpp','-o',exe],root/'build.log')
            list(pool.map(lambda n:measure(n,a.operation=='replay',exe),names))

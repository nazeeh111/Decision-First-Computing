"""Check a synchronous-source RTL loop, then quantify an extra word on the core pins."""
from pathlib import Path
import collections,json
from resident import DESIGNS,paths,FIXED_DELAY
from sim import readcases
from common import init,run,save_json,sha,ivl
from activity import to_network
from asic import library


def core_slots(length,words,demand):
    """Core pins from the first valid plane through retirement."""
    assert 1<=length<=len(words)
    for j,u in enumerate(words[:length]):
        yield 1,u,1,j,0
        if demand and j+1<length:
            yield 0,u,1,j+1,0
    # No issue means that the preceding accepted word remains on the bus.
    extra=(not demand) and length<len(words)
    yield int(extra),words[length if extra else length-1],0,0,1


def sim(name):
    root=Path('work/source')/name
    root.mkdir(parents=True,exist_ok=True)
    source,core=paths(name)
    demand=core!=name
    fixed=name in FIXED_DELAY
    waves=[]; n=0; stats={}
    def send(rst,wr,addr,data,rd,ra,due,ans,bus=(0,0,0)):
        val=0
        for v,w in [(rst,1),(wr,1),(addr,8),(data,32),(rd,1),(ra,8),(due,1),(ans,4),
                    (bus[0],1),(bus[1],1),(bus[2],32)]:
            assert 0<=v<1<<w
            val=val<<w|v
        waves.append(f'{val:x}')
    buckets=collections.defaultdict(list)
    for g,ans,length,ws in readcases('fixed' if fixed else core,16):
        buckets[g].append((ans,length,ws))
    desc=json.loads(Path('results/radio.json').read_text())
    names={v['group']:k for k,v in desc['groups'].items()}
    for g,queries in buckets.items():
        assert len(queries)==16
        for i,(_,_,words) in enumerate(queries):
            for j,u in enumerate(words):
                send(1,1,16*i+j,u,0,0,0,0)
        stream=[];due={}
        for i,(ans,l,words) in enumerate(queries):
            if demand:
                due[len(stream)+2*l]=ans
                for j in range(l):
                    stream.extend([16*i+j,None])
                continue
            due[len(stream)+l+FIXED_DELAY.get(name,1)]=ans
            stream.extend(16*i+j for j in range(l))
            if not fixed:
                stream.append(16*i+l if l<12 else None)
        n+=len(due)
        requests=sum(u is not None for u in stream)
        stats[names[g]]=dict(n=len(due),reads=requests,slots=len(stream),
                useful=sum(l for _,l,_ in queries))
        # Also test the input pins actually seen by the core, including invalid slots.
        if fixed:
            pins=[(1,1,u) for _,_,words in queries for u in words]
        else:
            pins=[(1,v,u) for _,l,words in queries for v,u,_,_,_ in core_slots(l,words,demand)]
        assert len(pins)==len(stream)
        # Include the last response as the page pointer wraps around to zero.
        for t in range(max(due)+1):
            req=stream[t%len(stream)]
            send(0,0,0,0,int(req is not None),req or 0,int(t in due),due.get(t,0),
                 pins[(t-1)%len(pins)] if t else (0,0,0))
    pattern=root/'pat.hex'
    pattern.write_text('\n'.join(waves)+'\n')
    tb=root/'bank.sv'
    tb.write_text(f"""module tb;
reg clk=0, rst, wr, r, d;
reg [3:0] w;
reg [31:0] data;
reg [7:0] addr,ra;
wire [3:0] ans;
wire done;
resident #(.FIXED({int(fixed)})) dut(clk,rst,wr,addr,data,done,ans);
reg [31:0] bus_word, held, shadow [0:255];
reg check_bus, bus_valid;
reg [89:0] vec [0:{len(waves)-1}];
integer i;
integer n;
initial begin
  n=0;
  $readmemh("{pattern}",vec);
  for(i=0;i<{len(waves)};i=i+1) begin
    {{rst,wr,addr,data,r,ra,d,w,check_bus,bus_valid,bus_word}}=vec[i]; #5;
    if(rst && wr) shadow[addr]=data;
    if(check_bus && (dut.engine.valid!==bus_valid || dut.engine.word!==bus_word))
      $fatal(1,"core bus edge %0d expected %b %h got %b %h",i,bus_valid,bus_word,dut.engine.valid,dut.engine.word);
    held=dut.word;
    if(dut.read!==r || (r && dut.request!==ra))
      $fatal(1,"read cycle %0d %h/%h %b/%b",i,dut.request,ra,dut.read,r);
    clk=1; #5;
    if(dut.valid!==r || dut.word!==(r ? shadow[ra] : held))
      $fatal(1,"read/hold after edge %0d",i);
    if(done!==d || (d && ans!==w))
      $fatal(1,"answer cycle %0d %h/%h %b/%b",i,ans,w,done,d);
    n=n+done; clk=0; #5;
  end
  $display("VERIFIED %0d",n); $finish;
end
endmodule
""")
    run(ivl()+['-s','tb','-o',root/'iv',tb,source,f'rtl/{core}.v'],root/'compile.log')
    sec=run(['vvp',root/'iv'],root/'run.log')
    assert f'VERIFIED {n}' in (root/'run.log').read_text()
    save_json(f'results/resident/{name}/test.json',dict(status='PASS',source=sha(source),model=sha(__file__),schedule=sha('bench/resident.py'),
       cases=desc['cases_sha256'],stimulus=sha('bench/sim.py'),bus_checked=True,
       core=sha(f'rtl/{core}.v'),stim=sha(pattern),tb=sha(tb),cycles=len(waves),queries=n,groups=stats,seconds=sec))
    print(name,'registered reads',n,len(waves),flush=True)


def pins(name,lib):
    # Reproduce the source's steady core-side stimulus. No RAM power credit.
    # The pipeline already accepts every supplied word in the main run.
    if name in FIXED_DELAY:
        return
    root=Path('work/source')/name
    source,core=paths(name)
    demand=core!=name
    trace=root/'prefetch.txt'
    group=next(u['group'] for k,u in json.loads(Path('results/radio.json').read_text())['groups'].items()
               if k=='noise100')
    queries=[(answer,length,words) for gid,answer,length,words in readcases(core,0) if gid==group]
    count=len(queries)
    assert count==3500
    reads=0
    with trace.open('w') as f:
        print('-1 1 0 0 0 0 0 0',file=f)
        print('-1 0 0 0 1 0 0 0',file=f)
        # Charge one continuous lap, with one uncharged warmup vector to
        # obtain the actual held word and winner preceding the first plane.
        for k,(answer,length,words) in enumerate([queries[-1]]+queries):
            g=0 if k else -1
            for v,u,ready,addr,done in core_slots(length,words,demand):
                print(g,0,v,format(u,'x'),ready,addr,done,answer if done else 0,file=f)
                if k: reads+=v
        print(-1,0,1,format(queries[0][2][0],'x'),1,0,0,0,file=f)
    assert reads==sum(l+int(not demand and l<len(w)) for _,l,w in queries)
    result={'n':count,'words':reads,'trace':sha(trace),'warmup':1,
            'model':sha(__file__),'code':sha('bench/netsim.cpp'),'activity':sha('bench/activity.py'),
            'stimulus':sha('bench/sim.py'),'cases':sha('work/radio/cases.txt')}
    for tech in ['chips','libmap']:
        net=Path('work')/tech/core/'net.json'
        to_network(net,lib if tech=='libmap' else None,root/'cells.txt')
        log=root/(tech+'.log')
        run(['work/netsim',root/'cells.txt',trace],log)
        data,status=log.read_text().splitlines()
        assert status.endswith(' '+str(count+1)) and status.startswith('PASS')
        _,cycles,useful,toggles,sinks,edges,load,clock=map(float,data.split())
        assert cycles==(2*useful if demand else useful+count)
        result[tech]=dict(net=sha(net),cycles=cycles,useful=useful,edges=edges,sinks=sinks,
            toggles=toggles,core_pj=(load+clock)*0.5*1.1**2/1000/count if tech=='libmap' else None)
    print(name,'mean words',reads/count,'core pins pJ',result['libmap']['core_pj'],flush=True)
    save_json(f'results/resident/{name}/prefetch.json',result)


if __name__=='__main__':
    init()
    import sys
    names=sys.argv[1:] or DESIGNS
    for n in names: sim(n)
    lib=library()
    for n in names: pins(n,lib)

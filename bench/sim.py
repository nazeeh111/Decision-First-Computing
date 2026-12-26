"""Drive cycle-accurate tests from precomputed signed-reference answers.

One train of back-to-back transactions for throughput and mapped activity,
then a separate randomized-availability run with abort and restart.
"""
from pathlib import Path
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import sys, random, json, argparse, time
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from common import init, run, save_json, sha, ivl, ice_model, jobs
from designs import config, emit, PRIMARY, TRANSFER, WIDTHS


CHIP_IO=('stream','buffer','bufref')


def dataid(name):
    return name.split('_')[0] if '_' in name else 'radio'


def readcases(name,limit,directed=False):
    a,mode,q=config(name)
    source=dataid(name)
    book=json.loads(Path('results/'+source+'.json').read_text())
    path=Path('work/'+source+'/cases.txt')
    if sha(path)!=book['cases_sha256']:
        raise ValueError('stale cases')
    key={'lift':'fold','rtgap':'gap','rtpair':'pair','rtsign':'sign','rtmin':'q1','fast':'fold','buffer':'fold','bufref':'pipe','stream':'fixed'}.get(mode,name.split('_')[-1])
    column=2+book['columns'].index(key)
    pergroup=Counter()
    groups={v['group']:k for k,v in book['groups'].items()}
    for row in path.open():
        r=row.split()
        group=int(r[0])
        if limit and pergroup[group]>=limit and (not directed or groups[group]!='directed'):
            continue
        pergroup[group]+=1
        words=[int(x,16) for x in r[-a.b:]]
        count=int(r[column])
        if mode=='lift':
            for j,word in enumerate(words):
                if word not in (0,(1<<a.n)-1):
                    if j>0 and word&a.active in a.pos:
                        count=min(count,j+1)
                    break
        yield group,int(r[1]),count,words


def trace(name,limit,stalls=False):
    a,mode,q=config(name)
    if mode in CHIP_IO:
        yield from stream_trace(name,limit,stalls)
        return
    continuous=mode in ('fixed','pipe')
    extra=1+len(range(2,(a.k-1).bit_length(),2)) if mode=='pipe' else 0
    rng=random.Random(0x802154)
    count=0
    due={}
    prev=0
    # Format (group,reset,valid,word,expected_ready,expected_addr,done,winner)
    yield (-1,1,0,0,0,0,0,0)
    if stalls:
        # A reset in the middle of a genuine tie aborts the partial vector.
        for i in range(a.b-1):
            yield (-1,0,1,0,1,i,0,0)
        yield (-1,1,1,(1<<a.n)-1,0,0,0,0)
        yield (-1,0,0,0,1,0,0,0)
    for group,ans,length,planes in readcases(name,limit,directed=stalls):
        for pos,word in enumerate(planes[:length]):
            while stalls and rng.random()<0.24:
                yield (group,0,0,rng.getrandbits(a.n),1,pos,int(count in due),due.pop(count,0))
                count+=1
            yield (group,0,1,word,1,pos,int(count in due),due.pop(count,0))
            prev=word
            count+=1
        assert count+extra not in due
        due[count+extra]=ans
        if not continuous:
            yield (group,0,1,prev,0,0,1,due.pop(count))
            count+=1
    while due:
        yield (-1,0,0,prev,1,0,int(count in due),due.pop(count,0))
        count+=1
    yield (-1,0,0,prev,1,0,0,0)


def stream_trace(name,limit,stalls):
    rng=random.Random(154)
    count=0
    due={}
    yield (-1,1,0,0,0,0,0,0)
    if stalls:
        for i in range(23):
            yield (-1,0,1,0,1,i,0,0)
        yield (-1,1,0,0,0,0,0,0)
    for group,ans,length,planes in readcases(name,limit,directed=stalls):
        for pos in range(32):
            word=sum(((u>>pos)&1)<<(11-j) for j,u in enumerate(planes))
            while stalls and rng.random()<.18:
                yield (group,0,0,rng.getrandbits(12),1,pos,int(count in due),due.pop(count,0))
                count+=1
            yield (group,0,1,word,1,pos,int(count in due),due.pop(count,0))
            count+=1
        if name=='stream':
            due[count+2]=ans
        else:
            wait=length+(3 if name=='bufref' else 1)
            for j in range(wait):
                end=(j+1==wait)
                yield (group,0,1,word,0,0,int(end),ans if end else 0)
                count+=1
    while due:
        yield (-1,0,0,0,1,0,int(count in due),due.pop(count,0))
        count+=1
    yield (-1,0,0,0,1,0,0,0)


def warm_trace(name,limit,path):
    counts=Counter(); reads=Counter(); answers=0
    with path.open('w') as f:
        for group,r,v,word,ready,addr,done,ans in trace(name,limit):
            f.write(f'{group} {r} {v} {word:x} {ready} {addr} {done} {ans}\n')
            if group>=0:
                counts[group]+=1
                reads[group]+=ready*v
            answers+=done
    return {'cycles':counts,'reads':reads,'queries':answers}


def simulate(name,limit=24,gate=False):
    rtl=emit(name)
    a,mode,q=config(name)
    nbits,abits=(12,5) if mode in CHIP_IO else (a.n,a.pa)
    key='gate' if gate else 'rtl'
    root=Path('work/sim')/(key+'_'+name)
    root.mkdir(parents=True,exist_ok=True)
    checks=[]
    for stalls in (False,True):
        pattern=root/f'pattern{int(stalls)}.mem'
        n=ans_count=read_count=0
        groups=Counter()
        with pattern.open('w') as f:
            for group,r,v,word,ready,addr,done,ans in trace(name,limit,stalls):
                x=r
                for data,w in [(v,1),(word,nbits),(ready,1),(addr,abits),(done,1),(ans,a.ia)]:
                    assert 0<=data<1<<w
                    x=(x<<w)|data
                f.write(f'{x:x}\n')
                n+=1
                ans_count+=done
                if group>=0:
                    groups[group]+=1
                    read_count+=ready*v
        checks.append(dict(stalls=stalls,pattern=pattern.as_posix(),sha256=sha(pattern),
            cycles=n,checked=ans_count,reads=read_count,group_cycles=groups))
    tb=root/'tb.sv'
    tb.write_text(f"""module tb;
  reg clk=0, rst, valid;
  reg [{nbits-1}:0] word;
  wire ready, done;
  wire [{abits-1}:0] addr;
  wire [{a.ia-1}:0] winner;
  core uut(.clk(clk),.rst(rst),.valid(valid),.word(word),.ready(ready),.addr(addr),.done(done),.winner(winner));
  localparam N={sum(e['cycles'] for e in checks)};
  reg [{a.ia+abits+nbits+3}:0] vec[0:N-1];
  reg er, ed;
  reg [{abits-1}:0] ea;
  reg [{a.ia-1}:0] ew;
  integer i,answers;
  initial begin
    $readmemh("{checks[0]['pattern']}",vec,0,{checks[0]['cycles']-1});
    $readmemh("{checks[1]['pattern']}",vec,{checks[0]['cycles']},N-1);
    answers=0;
    for(i=0;i<N;i=i+1) begin
      {{rst,valid,word,er,ea,ed,ew}}=vec[i]; #5;
      if (ready !== er || (ready && addr !== ea))
        $fatal(1,"request edge=%0d got ready=%b addr=%d expected %b %d",i,ready,addr,er,ea);
      clk=1; #5;
      if (done !== ed || (done && winner !== ew))
        $fatal(1,"response edge=%0d got done=%b winner=%d expected %b %d",i,done,winner,ed,ew);
      answers=answers+done;
      clk=0; #5;
    end
    $display("VERIFIED %0d %0d",answers,N);
    $finish;
  end
endmodule
""")
    artifact=rtl
    cmd=ivl()+['-s','tb','-o',root/'sim',tb]
    if gate:
        net=Path('work/chips')/name/'net.json'
        artifact=net
        assert json.loads(Path('results/chips',name,'map.json').read_text())['rtl']==sha(rtl)
        run(['yosys','-Q','-p',f'read_json {net}; write_verilog -noattr -noexpr {root}/post.v'],root/'post.log')
        cmd.insert(1,'-DNO_ICE40_DEFAULT_ASSIGNMENTS')
        cmd+=[ice_model(),root/'post.v']
    else:
        cmd.append(rtl)
    duration=run(cmd,root/'compile.log')
    duration+=run(['vvp',root/'sim'],root/'run.log',timeout=3000)
    msg=(root/'run.log').read_text()
    expected=f"VERIFIED {sum(d['checked'] for d in checks)} {sum(d['cycles'] for d in checks)}"
    assert expected in msg,msg
    save_json(f'results/sim/{key}_{name}.json',dict(checks=checks,seconds=duration,
              artifact=sha(artifact),tb=sha(tb),limit=limit,expected=expected,status='PASS'))
    print(name,key,expected,round(duration,2),flush=True)


if __name__=='__main__':
    init()
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='*',default=PRIMARY+TRANSFER+WIDTHS)
    p.add_argument('--limit',type=int,default=24,help='queries per group per run, 0 for all')
    p.add_argument('--gate',action='store_true')
    args=p.parse_args()
    with ThreadPoolExecutor(max_workers=jobs()) as pool:
        list(pool.map(lambda n:simulate(n,args.limit,args.gate),args.names))

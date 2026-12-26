"""Independent verification of the broadcast-witness implementation."""
from pathlib import Path
from collections import Counter
from verify import Proof,sha,init,run,save_json,flat
import json


def module(rtl,name):
    assert rtl.count('module '+name+'(')==1
    return 'module '+name+'('+rtl.split('module '+name+'(',1)[1].split('endmodule',1)[0]+'endmodule\n'


def digits(p,src):
    layout=Path('results/deep/layout.json')
    plan=json.loads(layout.read_text())
    q,h,c=map(plan.get,['quartets','halves','rows'])
    assert (len(q),len(h),len(c))==(28,24,16)
    for blocks,size,limit in ((q,4,32),(h,2,28),(c,2,24)):
        assert all(len(w)==size and len(set(w))==size and
                   all(type(i)==int and 0<=i<limit for i in w) for w in blocks)
    body=module(src,'df_counts').replace('module df_counts(','module check(').rsplit('endmodule',1)[0]
    claims=['assert(digits==(word ^ {32{~first}}));']
    for i,row in enumerate(q):
        terms=[f"{{2'b0,digits[{j}]}}" for j in row]
        claims.append(f"assert(q{i}==({'+'.join(reversed(terms))}));")
    for i,(a,b) in enumerate(h):
        claims.append(f"assert(h{i}==(q{b}+q{a}));")
    for i,(a,b) in enumerate(c):
        assert Counter(k for u in (a,b) for j in h[u] for k in q[j])==Counter(p.rows[i])
        claims.append(f"assert({flat('costs',i,5)}==(h{b}+h{a}));")
        terms=[('!' if j in p.rows[i] else '')+f'word[{j}]' for j in range(32)]
        claims.append(f"assert(perfect[{i}]==({'&&'.join(terms)}));")
    p.check('counts',body+'\n  always @* begin\n    '+'\n    '.join(claims)+'\n  end\nendmodule\n')
    p.results['layout']=sha(layout)


def top(p,src):
    net=p.root/'net.json'
    run(['yosys','-Q','-p',f'read_verilog {p.rtl}; hierarchy -check -top core; proc; check -assert; write_json {net}'],p.root/'net.log')
    mods=json.loads(net.read_text())['modules']
    m=mods['core']
    sig={k:v['bits'] for k,v in m['netnames'].items()}
    assert {k:len(v['bits']) for k,v in m['ports'].items()}==dict(clk=1,rst=1,valid=1,word=32,ready=1,addr=4,done=1,winner=4)
    def verify(name,kind,links):
        cell=m['cells'][name]
        assert cell['type']==kind and cell['connections']=={k:sig[v] for k,v in links.items()}
        assert all(len(cell['connections'][k])==len(v['bits']) for k,v in mods[kind]['ports'].items())
    verify('counts','df_counts',dict(word='word',first='first',costs='costs',perfect='perfect'))
    verify('witnesses','df_parallel',dict(raw='raw',live='live',bucket='bucket',alone='alone'))
    verify('advance','df_offset',dict(raw='raw',live='live',bucket='bucket',costs='costs',result='result'))
    verify('resolve','df_winner',dict(raw='raw',bucket='bucket',best='best'))
    stubs=[]
    for name,child in mods.items():
        if name=='core':continue
        ports=[];free=[]
        for pin,desc in child['ports'].items():
            ports.append(f"{desc['direction']} [{len(desc['bits'])-1}:0] {pin}")
            if desc['direction']=='output':free.append(f'assign {pin}=$anyseq;')
        stubs+=['module '+name+'('+','.join(ports)+');',*free,'endmodule']
    body=module(src,'core').replace('module core(','module check(').rsplit('endmodule',1)[0]
    p.check('clock','\n'.join(stubs)+'\n'+body+"""
  wire finish = (count!=0) && (count==12 || matched || alone);
  reg r,old_finish,good;
  reg [3:0] cnt,index;
  reg [95:0] z;
  always @(posedge clk) begin
    r<=rst;
    old_finish<=finish;
    index<=best;
    z<=valid ? result : raw;
    good<=valid ? (count==0 && perfect!=0) : matched;
    cnt<=count+valid;
  end
  always @* begin
    assert(first==(count==0));
    assert(ready==(!finish && !rst));
    if(count<=12) assert(addr==(count==12 ? 0 : count));
    assert(done==(!r && old_finish));
    if(done) assert(winner==index);
    if(r || old_finish) assert(count==0 && !matched && raw==0);
    else assert(count==cnt && matched==good && raw==z);
  end
endmodule
""",True)


def prove():
    init()
    p=Proof('parallel','specs/radio.json','fold',4)
    assert (p.n,p.k,p.w,p.b,p.h,p.lim)==(32,16,16,12,10,13)
    rtl=p.rtl.read_text()
    f=Path('results/proof/fast.json')
    prior=json.loads(f.read_text())
    assert prior['status']=='PASS' and prior['spec_sha256']==sha(p.spec)
    assert prior['checker_sha256']==sha('proof/retime.py') and prior['prerequisite_checker']==sha('proof/verify.py')
    assert prior['rtl_sha256']==sha('rtl/fast.v') and prior['prerequisite_rtl']==sha('rtl/fold.v')
    ref=Path('rtl/fast.v').read_text()
    digits(p,rtl)
    top(p,rtl)
    p.check('step',rtl+''.join(module(ref,n) for n in ('df_trim','df_advance','df_resolve'))+"""
module check(input [95:0] z,input [79:0] c);
  wire [15:0] live, small_raw, legal, gold_live;
  wire [2:0] bucket;
  wire alone, gold_alone;
  wire [3:0] best, gold_best;
  wire [5:0] base;
  wire [63:0] norm;
  wire [95:0] result, gold;
  df_parallel a(z,live,bucket,alone);
  df_offset b(z,live,bucket,c,result);
  df_winner w(z,bucket,best);
  df_trim r(z,norm,base);
  df_advance u(norm,c,gold);
  df_resolve v(norm,gold_alone,gold_best);
  genvar i;
  generate for(i=0;i<16;i=i+1) begin
    assign small_raw[i]=z[6*i+:6]<=22;
    assign legal[i]=c[5*i+:5]<=16;
    assign gold_live[i]=norm[4*i+:4]!=15;
  end endgenerate
  always @* if (|small_raw) begin
    assert(live==gold_live);
    assert({1'b0,bucket,2'b0}==base);
    assert(alone==gold_alone);
    assert(best==gold_best);
    if(&legal) assert(result==gold);
  end
endmodule
""")
    p.results.update(mode='parallel',checker_sha256=sha(__file__),prior=sha(f),
                     base=sha('proof/verify.py'),status='PASS')
    save_json('results/proof/parallel.json',p.results)


if __name__=='__main__':prove()

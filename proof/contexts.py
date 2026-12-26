"""Check the register transfer, exact refinement and synchronous memory by composition."""
from pathlib import Path
import sys,json
from verify import Proof,sha,init,run,save_json
if not __debug__: raise RuntimeError('checks require assertions')


def module(text,name):
    assert text.count('module '+name+'(')==1
    return 'module '+name+'('+text.split('module '+name+'(',1)[1].split('endmodule',1)[0]+'endmodule\n'


def stub(name,child):
    ports=[];free=[]
    for pin,d in child['ports'].items():
        ports.append(f"{d['direction']} [{len(d['bits'])-1}:0] {pin}")
        if d['direction']=='output':free.append(f'assign {pin}=$anyseq;')
    return '\n'.join(['module '+name+'('+','.join(ports)+');',*free,'endmodule',''])


def transfer(p,mods,src,tight):
    # Every data-producing child output is an independent arbitrary signal.
    head=''.join(stub(k,v) for k,v in mods.items() if k.startswith('df_'))
    core=module(src,'core').replace('module core(','module check(').rsplit('endmodule',1)[0]
    wide=p.name=='wide'
    end=4 if p.name in ('refined','wide') else 3
    width=256 if wide else 64
    fin=f'(p{end}==12 || certified!=0)' if tight else '(p3==12 || match3 || alone)'
    claims=[f"""
  wire reference_read = !rst && step && (active || looping || cursor < 16);
  wire [5:0] reference_id = active ? saved_tag : cursor;
  wire [3:0] reference_pos = active ? saved_pos : 0;
  wire reference_done = v{end} && {fin};
  always @* begin
    assert(read == reference_read);
    assert(request == {{reference_id[3:0],reference_pos}});
    assert(first1 == (p1==0));
    assert(terminal == {fin});
  end"""]
    def claim(reg,w,expr):
        claims.append(f"""
  reg [{w-1}:0] expected_{reg};
  always @(posedge clk) expected_{reg} <= {expr};
  always @* assert({reg}==expected_{reg});""")
    def resettable(reg,x,w=1):
        claim(reg,w,f'rst ? 0 : (step ? ({x}) : {reg})')
    def stored(reg,w,en,data):
        claim(reg,w,f'(!rst && step && ({en})) ? ({data}) : {reg}')
    claim('done',1,'!rst && step && reference_done')
    resettable('cursor','cursor + (reference_read && !active)',6)
    resettable('active',f'v{end} && !reference_done')
    for j in range(1,end+1):
        resettable('v'+str(j),'reference_read' if j==1 else 'v'+str(j-1))
    stored('t1',6,'reference_read','reference_id')
    stored('p1',4,'reference_read','reference_pos')
    stored('g1',width,'reference_read','active ? saved : 0')
    for j in range(2,end+1):
        old=str(j-1)
        stored('t'+str(j),6,'v'+old,'t'+old)
        stored('p'+str(j),4,'v'+old,'p'+old+(' + 1' if j==2 else ''))
    stored('raw2',256 if wide else 96,'v1','next_raw')
    stored('g3',width,'v2','raw2' if wide else 'trimmed')
    if wide:
        stored('local3',64,'v2','trimmed')
        stored('full4',256,'v3','g3')
    if end==4:stored('g4',64,'v3','corrected')
    if not tight:
        stored('match2',1,'1','(p1==0) && (perfect!=0)')
        stored('match3',1,'1','match2')
    for n,w,x in [('saved_tag',6,f't{end}'),('saved_pos',4,f'p{end}'),('saved',width,'full4' if wide else f'g{end}'),
                  ('tag',6,f't{end}'),('winner',4,'best')]:
        stored(n,w,f'v{end}',x)
    p.check('controller',head+core+'\n'.join(claims)+'\nendmodule\n',True)


def memory(p,mods,src):
    body=module(src,'resident').replace('module resident(','module check(').rsplit('endmodule',1)[0]
    # A free engine can request arbitrary addresses. Each arbitrary watched RAM
    # location has to be preserved or written on exactly the right edge.
    p.check('ram',stub('core',mods['core'])+body+"""
  wire [7:0] watch=$anyseq;
  reg [7:0] prev;
  reg [31:0] expected_data, expected_word;
  always @(posedge clk) begin
    prev<=watch;
    expected_data<=(rst && wr && watch==waddr) ? wdata : ram[watch];
    expected_word<=read ? ram[request] : word;
  end
  always @* begin
    assert(ram[prev]==expected_data);
    assert(word==expected_word);
  end
endmodule
""",True)


def binding(p,src,tight):
    net=p.root/'structure.json'
    run(['yosys','-Q','-p',f'read_verilog {p.rtl}; hierarchy -check -top resident; proc; check -assert; write_json {net}'],p.root/'net.log')
    mods=json.loads(net.read_text())['modules']
    def link(parent,label,kind,**ports):
        m=mods[parent];child=mods[kind]
        inst=m['cells'][label]
        assert inst['type']==kind and inst['connections']=={k:m['netnames'][v]['bits'] for k,v in ports.items()}
        assert {k:len(v['bits']) for k,v in child['ports'].items()}=={k:len(x) for k,x in inst['connections'].items()}
    expected=dict(clk=1,rst=1,wr=1,waddr=8,wdata=32,step=1,looping=1,done=1,winner=4,tag=6)
    assert {k:len(v['bits']) for k,v in mods['resident']['ports'].items()}==expected
    for k,v in mods['resident']['ports'].items():
        assert v['direction']==('output' if k in ('done','winner','tag') else 'input')
    link('resident','engine','core',**{k:k for k in ('clk','rst','step','looping','word','read','request','done','winner','tag')})
    link('core','counts','df_counts',word='word',first='first1',costs='costs',perfect='perfect')
    last=4 if p.name in ('refined','wide') else 3
    if p.name=='wide':
        link('core','add','df_acc',prior='g1',costs='costs',updated='next_raw')
        link('core','trim','df_local',totals='raw2',minima='trimmed')
        link('core','fine','df_compare',totals='g3',minima='local3',gaps='corrected')
    else:
        link('core','add','df_advance',prior='g1',costs='costs',raw='next_raw')
        link('core','trim','df_trim',raw='raw2',updated='trimmed',base='unused')
    link('core','choose','df_resolve',vals='g'+str(last),alone='alone',winner='best')
    if p.name=='refined':
        link('core','fine','df_refine',coarse='g3',exact='corrected')
    if tight:
        link('core','test','df_cert',vals='g'+str(last),count='p'+str(last),certified='certified')
    transfer(p,mods,src,tight)
    memory(p,mods,src)


def full_costs(p,src):
    # Check four disjoint minima, then a second four-way minimum. Cut at
    # the actual separating register. Each valid path represents the same
    # full-width totals, by the independent transfer check.
    p.check('partial',module(src,'df_acc')+module(src,'df_local')+"""
module check(input [255:0] x,input [79:0] digit);
  wire [255:0] y;
  wire [63:0] mins;
  wire [15:0] seen;
  df_acc a(x,digit,y);
  df_local l(x,mins);
  genvar i,j;
  generate for (i=0;i<16;i=i+1) begin
    wire [15:0] v=x[16*i+:16];
    wire [4:0] d=digit[5*i+:5];
    wire [15:0] current=mins[16*(i/4)+:16];
    assign seen[i]=(v==current);
    always @* begin
      if (v<=32752 && d<=16) assert(y[16*i+:16]==v*2+d);
      assert(current<=v);
    end
  end
  for (j=0;j<4;j=j+1) begin
    always @* assert(|seen[j*4+:4]);
  end endgenerate
endmodule
""")
    witness=module(src,'df_compare').replace(');',',output [15:0] observed);',1)
    witness=witness.replace('endmodule','assign observed=lowest;\nendmodule')
    p.check('full_width',witness+"""
module check(input [255:0] x,input [63:0] mins);
  wire [63:0] gaps;
  wire [3:0] seen;
  wire [15:0] lowest;
  df_compare c(x,mins,gaps,lowest);
  genvar i,j;
  generate for (i=0;i<4;i=i+1) begin
    assign seen[i]=(lowest==mins[16*i+:16]);
    always @* assert(lowest<=mins[16*i+:16]);
  end
  for (j=0;j<16;j=j+1) begin
    wire [15:0] v=x[16*j+:16];
    always @* if (lowest<=v) begin
      if (v-lowest<10) assert(gaps[4*j+:4]==v-lowest);
      else assert(gaps[4*j+:4]==15);
    end
  end endgenerate
  always @* assert(|seen);
endmodule
""")


def prove(name):
    assert name in ('interleaved','refined','normalized','wide')
    tight=name!='interleaved'
    p=Proof(name,'specs/radio.json','fold',1 if tight else 4)
    assert (p.n,p.b,p.k,p.h,p.w)==(32,12,16,10,16)
    src=p.rtl.read_text()
    verified={}
    for base,checker in [('parallel','parallel'),('fast','retime'),('boundpair','bounded')]:
        evidence=Path('results/proof',base+'.json')
        data=json.loads(evidence.read_text())
        assert data['status']=='PASS' and data['spec_sha256']==sha(p.spec)
        assert data['checker_sha256']==sha('proof/'+checker+'.py')
        path=Path('rtl',base+'.v')
        assert data['rtl_sha256']==sha(path)
        verified[base]=path.read_text()
        p.results.setdefault('uses',{})[base]=sha(evidence)
    assert module(src,'df_counts')==module(verified['parallel'],'df_counts')
    if name=='wide':
        full_costs(p,src)
    else:
        source='boundpair' if name=='normalized' else 'fast'
        for block in ('df_advance','df_trim'):
            assert module(src,block)==module(verified[source],block)
    assert module(src,'df_resolve')==module(verified['boundpair' if tight else 'fast'],'df_resolve')
    if tight:
        assert module(src,'df_cert')==module(verified['boundpair'],'df_cert')
    if name=='refined':
        assert module(src,'df_advance')==module(verified['boundpair'],'df_advance')
        exact=module(verified['boundpair'],'df_trim').replace('module df_trim(','module reference(')
        p.check('refinement',src+exact+"""
module check(input [95:0] z);
  wire [63:0] coarse,direct,refined;
  wire [5:0] u,v;
  wire [15:0] low;
  df_trim upper(z,coarse,u);
  df_refine lower(coarse,refined);
  reference gold(z,direct,v);
  genvar i;
  generate for (i=0;i<16;i=i+1) begin
    assign low[i]=z[i*6+:6]<=16;
  end endgenerate
  always @* if (|low) assert(refined==direct);
endmodule
""")
    binding(p,src,tight)
    slots=5 if name in ('wide','refined') else 4
    assert 12*slots<64
    p.results.update(mode=name,contexts=slots,tag_modulus=64,checker_sha256=sha(__file__),
                     proof_driver=sha('proof/verify.py'),status='PASS')
    save_json('results/proof/'+name+'.json',p.results)


if __name__=='__main__':
    init()
    for name in sys.argv[1:] or ('interleaved','refined','normalized','wide'):prove(name)

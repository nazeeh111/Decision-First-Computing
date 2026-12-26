"""Instance validator. Reads the specification and submitted RTL, never the generator.

Yosys lowers the actual hierarchy. Check counting cones and the connections at
the cut. SAT checks the rest of each datapath and a universal controller step.
Z3 checks integer obligations for every remaining suffix length. See PROOF.md.
"""
import sys, json, argparse, itertools, time
from collections import Counter
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from common import init, run, save_json, sha

if not __debug__:
    raise RuntimeError("Validation requires Python assertions enabled")


def flat(v,i,w):
    return f"{v}[{w*i+w-1}:{w*i}]"


def combine(op,v):
    return '('+f') {op} ('.join(v)+')'


class Proof:
    def __init__(self,name,spec,mode,q,bits=None,source=None):
        self.name=name
        self.root=Path('work/proof')/name
        self.root.mkdir(exist_ok=True,parents=True)
        self.spec=Path(spec)
        obj=json.loads(self.spec.read_text())
        assert set(obj)==set('bits objective tie rows'.split())
        assert obj['objective']=='argmax_bipolar' and obj['tie']=='lowest_index'
        rows=obj['rows']
        self.b=b=bits or obj['bits']
        self.n=n=len(rows[0])
        self.k=k=len(rows)
        assert 2<=b<=32 and 2<=k<=64 and 1<=n<=256 and len(set(rows))==k
        assert all(len(r)==n and set(r)<=set('01') and r.count('1')==rows[0].count('1') for r in rows)
        # Sets of column indices, directly in the specified left-to-right order.
        orig=[{j for j,c in enumerate(row) if c=='1'} for row in rows]
        erased=set.intersection(*orig)
        self.rows=[s-erased for s in orig]
        self.w=w=len(self.rows[0])
        self.c=w.bit_length()
        self.h=max(len(x-y) for x in self.rows for y in self.rows)
        assert all(len(x-y)==len(y-x)>0 for x,y in itertools.permutations(self.rows,2))
        assert q>0 and q&(q-1)==0
        self.q=q
        self.lim=self.h+q-1
        self.s=self.lim.bit_length()
        self.dead=2**self.s-1
        self.r=(self.dead*2+w).bit_length()
        self.full=(w*((1<<b)-1)).bit_length()
        self.iw=(k-1).bit_length()
        self.pw=(b-1).bit_length()
        self.mode=mode
        assert mode in ['fold','plain','fixed']
        self.rtl=Path(source or ('rtl/'+name+'.v'))
        self.results=dict(rtl=str(self.rtl),spec=str(self.spec),rtl_sha256=sha(self.rtl),
                          spec_sha256=sha(self.spec),checker_sha256=sha(__file__),
                          mode=mode,bits=b,bucket=q if mode!='fixed' else None,
                          inputs_exponent=n*b,radius=self.h,weight=w,checks={})

    def check(self,key,text,seq=False):
        v=self.root/(key+'.sv')
        log=self.root/(key+'.log')
        v.write_text(text)
        steps='-seq 2 -prove-skip 1' if seq else ''
        cmd=f"read_verilog -formal -sv {v}; prep -top check -flatten; chformal -lower; memory_map; opt; check -assert; sat -verify -prove-asserts {steps} -show-inputs -show-outputs"
        sec=run(['yosys','-Q','-p',cmd],log,timeout=1800)
        res=log.read_text()
        assert 'SAT proof finished - no model found: SUCCESS!' in res
        assert 'Import proof for assert' in res
        assert 'Warning: Resizing cell port' not in res
        self.results['checks'][key]=dict(status="UNSAT",engine="yosys sat",seconds=sec,
             harness_sha256=sha(v),command=cmd,proof_lines=[l.strip() for l in res.splitlines()
                 if 'Solving problem with' in l or 'SAT proof finished' in l])
        print(self.name,key,'PASS',sec,flush=True)

    def structure(self):
        path=self.root/'net.json'
        cmd=f"read_verilog {self.rtl}; hierarchy -check -top core; proc; check -assert; write_json {path}"
        sec=run(['yosys','-Q','-p',cmd],self.root/'net.log')
        mods=json.loads(path.read_text())['modules']
        top=mods['core']
        sig={n:p['bits'] for n,p in top['netnames'].items()}
        assert {n:(p['direction'],len(p['bits'])) for n,p in top['ports'].items()}=={
           'clk':('input',1),'rst':('input',1),'valid':('input',1),'word':('input',self.n),
           'ready':('output',1),'addr':('output',self.pw),'winner':('output',self.iw),'done':('output',1)}
        def instance(name,mod,links):
            cell=top['cells'][name]
            assert cell['type']==mod
            assert cell['connections']=={port:sig[wire] for port,wire in links.items()}
            assert all(len(cell['connections'][p])==len(desc['bits']) for p,desc in mods[mod]['ports'].items())
        instance('counts','df_digit',dict(word='data',first='first',costs='costs',perfect='perfect'))
        if self.mode=='fixed':
            instance('step','df_full',dict(prior='prior',costs='costs',pos='pos',updated='updated',settled='settled',winner='best'))
        else:
            instance('step','df_update',dict(prior='prior',costs='costs',updated='updated',base='unused'))
            instance('resolve','df_resolve',dict(vals='updated',alone='settled',winner='best'))
        # A linear certificate over the actual Yosys netlist. Treat bit variables
        # as indeterminates, proving every addend once with no carry truncation.
        m=mods['df_digit']
        bits=m['netnames']['bits']['bits']
        assert len(bits)==self.n and len(set(bits))==self.n
        leaves={tuple([b]+['0']*(self.c-1)):Counter([j]) for j,b in enumerate(bits)}
        gates={}
        for cell in m['cells'].values():
            if cell['type']!='$add':
                continue
            p=cell['parameters']
            a=cell['connections']
            assert int(p['A_SIGNED'],2)==int(p['B_SIGNED'],2)==0
            assert len(a['Y'])==len(a['A'])==len(a['B'])==self.c
            gates[tuple(a['Y'])]=(tuple(a['A']),tuple(a['B']))
        def polynomial(out):
            if out in leaves:
                return leaves[out]
            a,b=gates[out]
            total=polynomial(a)+polynomial(b)
            assert sum(total.values())<1<<len(out)
            return total
        cost=m['ports']['costs']['bits']
        assert len(cost)==self.c*self.k
        assert all(polynomial(tuple(cost[j*self.c:(j+1)*self.c]))==Counter(row) for j,row in enumerate(self.rows))
        self.results['checks']['cut']=dict(status='checked',engine='Yosys JSON + coefficients',
              verified_adders=len(gates),lanes=self.k,seconds=sec,command=cmd)
        self.mods=mods
        print(self.name,'port bindings and digit polynomials PASS',flush=True)

    def digits(self):
        n,k=self.n,self.k
        # Observe the very wires used as polynomial leaves via a verification-only output.
        active=set.union(*self.rows)
        checks=[]
        for i,s in enumerate(self.rows):
            terms=[('!' if j in s else '')+f'word[{j}]' for j in sorted(active)]
            checks.append(f"    assert(perfect[{i}] == ({combine('&&',terms)}));")
        raw=self.rtl.read_text().split('module df_digit(',1)[1].split('endmodule',1)[0]
        digit='module df_digit('+raw.replace(');',f', output [{n-1}:0] observed);',1)
        digit+='assign observed = bits;\nendmodule\n'
        self.check('encode',digit+f"""
module check(input [{n-1}:0] word,input first);
  wire [{n-1}:0] observed;
  wire [{k-1}:0] perfect;
  df_digit dut(.word(word),.first(first),.observed(observed),.perfect(perfect));
  always @* begin
    assert(observed == (word ^ {{{n}{{!first}}}}));
{chr(10).join(checks)}
  end
endmodule
""")

    def fold(self):
        s,r,k,c,q=self.s,self.r,self.k,self.c,self.q
        lines=[self.rtl.read_text(),f"""
module check(input [{k*s-1}:0] x,input [{k*c-1}:0] a);
  wire [{k*s-1}:0] y;
  wire [{r-1}:0] f;
  df_update dut(.prior(x),.costs(a),.updated(y),.base(f));
  wire [{k-1}:0] legal, before_low, after_low, ok;"""]
        for i in range(k):
            x,y,a=flat('x',i,s),flat('y',i,s),flat('a',i,c)
            # Two spare bits on all independent reference expressions.
            lines.append(f"""
  wire [{r+1}:0] v{i} = {x} * 2 + {a};
  assign legal[{i}] = ({x} < {self.lim} || {x} == {self.dead}) && {a} <= {self.w};
  assign before_low[{i}] = {x} < {q};
  assign after_low[{i}] = {y} < {q};
  assign ok[{i}] = ({x} == {self.dead}) ? ({y} == {self.dead}) :
      ({y} == {self.dead}) ? (v{i} >= f + {self.lim}) :
      ({y} < {self.lim} && v{i} == ({{2'b00, f}} + {y}));""")
        lines.append(f"""
  always @* if ((&legal) && (|before_low)) begin
    assert(&ok);
    assert(|after_low);
    assert((f & {q-1}) == 0);
  end
endmodule""")
        self.check('translation','\n'.join(lines))
        lines=[self.rtl.read_text(),f"""
module check(input [{k*s-1}:0] y);
  wire [{self.iw-1}:0] j;
  wire alone;
  df_resolve dut(.vals(y),.alone(alone),.winner(j));
  wire [{k-1}:0] low, legal, live, better;
  wire [{s-1}:0] chosen = y[j*{s} +: {s}];"""]
        for i in range(k):
            y=flat('y',i,s)
            lines.append(f"""  assign low[{i}] = {y} < {q};
  assign legal[{i}] = {y} < {self.lim} || {y} == {self.dead};
  assign live[{i}] = {y} != {self.dead};
  assign better[{i}] = ({y} < chosen) || ({y} == chosen && {i} < j);""")
        lines.append(f"""
  always @* if ((&legal) && (|low)) begin
    assert(j < {k} && chosen < {q} && !(|better));
    assert(alone == (live == ({k}'d1 << j)));
  end
endmodule""")
        self.check('resolve','\n'.join(lines))

    def conventional(self):
        # Independently reconstruct the stable minimum reduction from actual
        # wire IDs. This avoids a hard monolithic SAT proof of a 16-way argmin.
        k,t,c=self.k,self.full,self.c
        m=self.mods['df_full']
        mux={tuple(d['connections']['Y']):d['connections'] for d in m['cells'].values() if d['type']=='$mux'}
        le={tuple(d['connections']['Y']):d for d in m['cells'].values() if d['type']=='$le'}
        outputs=m['ports']['updated']['bits']
        def walk(ix,value=None):
            if all(bit in ('0','1') for bit in ix):
                j=int(''.join(reversed(ix)),2)
                assert j<k and value==outputs[t*j:t*(j+1)]
                return [j]
            node=mux[tuple(ix)]
            comp=le[tuple(node['S'])]
            for p in ['A_SIGNED','B_SIGNED']:
                assert int(comp['parameters'][p],2)==0
            a,b=comp['connections']['A'],comp['connections']['B']
            assert len(a)==len(b)==t
            if value is not None:
                assert mux[tuple(value)]==dict(A=b,B=a,S=node['S'],Y=value)
            # In Yosys a mux selects B for S=1. Thus ties go to the left.
            return walk(node['B'],a)+walk(node['A'],b)
        assert walk(m['ports']['winner']['bits'])==list(range(k))
        self.results['checks']['tournament']=dict(status='checked',engine='ordered Yosys mux and unsigned comparison proof',leaves=k)
        body=[self.rtl.read_text(),f"""
module check(input [{k*t-1}:0] x,input [{k*c-1}:0] a,input [{self.pw-1}:0] pos);
  wire [{k*t-1}:0] y;
  wire [{self.iw-1}:0] j;
  wire settled;
  df_full dut(.prior(x),.costs(a),.pos(pos),.updated(y),.settled(settled),.winner(j));"""]
        for i in range(k):
            x,y,a=flat('x',i,t),flat('y',i,t),flat('a',i,c)
            body.append(f"""  wire [{t-1}:0] expected{i} = 2*{x} + {a};
  always @* assert({y} == expected{i});""")
        body.append("""  always @* assert(!settled);
endmodule""")
        self.check('accumulator','\n'.join(body))

    def controller(self):
        # Replace only previously checked submodules by free output vectors.
        # This checks every composition input, including impossible digit/cost tuples.
        # Their actual bindings are checked by structure() on the unmodified RTL.
        stubs=[]
        for name,m in self.mods.items():
            if name=='core':
                continue
            ports=[]; assignments=[]
            for port,d in m['ports'].items():
                ports.append(f"{d['direction']} [{len(d['bits'])-1}:0] {port}")
                if d['direction']=='output':
                    assignments.append(f"  assign {port} = $anyseq;")
            stubs += [f"module {name}("+','.join(ports)+');',*assignments,'endmodule']
        core=self.rtl.read_text().split('module core(',1)[1].split('endmodule',1)[0]
        cond='(pos == 0) && (|perfect)' if self.mode=='fold' else "1'b0"
        ready='!rst' if self.mode=='fixed' else '!rst && !expected_stop'
        # A cascade prioritizing the lowest index. of perfect, at most one can be true.
        pick=' '.join(f"perfect[{i}] ? {self.iw}'d{i} :" for i in range(self.k))+f" {self.iw}'d0"
        harness='\n'.join(stubs)+'\nmodule check('+core+f"""
  wire sign_ok = {cond};
  wire expected_stop = pending && (sign_ok || settled || (pos == {self.b-1}));
  wire [{self.iw-1}:0] picked = sign_ok ? ({pick}) : best;
  wire [{self.pw-1}:0] request = (pending && pos == {self.b-1}) ? 0 : (pos + pending);
  reg was_rst, was_fire, was_stop, was_pending;
  reg [{self.n-1}:0] saved_word;
  reg [{self.iw-1}:0] saved_pick;
  reg [{self.pw-1}:0] saved_pos;
  reg [{len(self.mods['core']['netnames']['prior']['bits'])-1}:0] saved_prior, saved_next;
  always @(posedge clk) begin
    was_rst <= rst;
    was_fire <= valid && ready;
    was_stop <= expected_stop;
    was_pending <= pending;
    saved_word <= word;
    saved_pick <= picked;
    saved_pos <= pos;
    saved_prior <= prior;
    saved_next <= updated;
  end
  always @* begin
    assert(first == (pos == 0));
    assert(ready == ({ready}));
    assert(addr == request);
    if (was_rst) begin
      assert(!pending && !done && prior==0 && pos==0);
    end else begin
      assert(pending == was_fire);
      if (pending) assert(data == saved_word);
      assert(done == was_stop);
      if (done) begin
        assert(winner == saved_pick);
        assert(prior==0 && pos==0);
      end else if (was_pending) begin
        assert(prior == saved_next);
        if (saved_pos < {self.b-1}) assert(pos == saved_pos + 1);
      end else begin
        assert(prior == saved_prior && pos == saved_pos);
      end
    end
  end
endmodule
"""
        self.check('controller',harness,seq=True)

    def algebra(self):
        """Integer lemmas, one arbitrary survivor and one arbitrary opposing row."""
        k,b,h,q,w=self.k,self.b,self.h,self.q,self.w
        claims=[]
        def goal(desc,assume,bad):
            claims.append(f'; {desc}\n(push)\n(assert (and {assume} {bad}))\n(check-sat)\n(pop)')
        goal('initialization','(= p 0) (= off 0) (= g 0)','(not (= p (+ g off)))')
        goal('common translation preserves prefix','(= p (+ off g)) (= y (- (+ (* 2 g) a) f))',
             '(not (= (+ (* 2 p) a) (+ y (+ (* 2 off) f))))')
        goal('upper witness implies strict lead',
             f'(>= u (+ f {self.lim})) (>= v f) (< v (+ f {q}))',f'(< (- u v) {h})')
        goal('stable priority under translation',
             '(= p (+ off g)) (= u (+ off y))',
             '(or (xor (< p u) (< g y)) (xor (= p u) (= g y)))')
        goal('cost ordering reverses the bipolar score',
             f'(= p (- {w*((1<<(b-1))-1)} g)) (= v (- {w*((1<<(b-1))-1)} y))',
             '(or (xor (< p v) (> (- (* 2 g) off) (- (* 2 y) off))) (xor (= p v) (= g y)))')
        scale=1<<(b-1)
        goal('signed word to complemented low digits',
             f'(<= 0 a) (<= a 1) (<= 0 y) (< y {scale}) (= p (- y (* a {scale})))',
             f'(not (= (- {scale-1} p) (+ (* a {scale}) (- {scale-1} y))))')
        for t in range(1,b+1):
            S=1<<(b-t)
            goal(f'{t} exact reference width and range',
                 f'(<= 0 p) (<= p {w*((1<<(t-1))-1)}) (<= 0 a) (<= a {w}) (= y (+ (* 2 p) a))',
                 f'(or (< y 0) (> y {w*((1<<t)-1)}) (>= y {1<<self.full}))')
            # u is the sum of the eliminated row's suffixes on exclusive chips.
            # v is the sum belonging exclusively to the competing row.
            goal(f'{t} excluded row cannot win under any completion',
                 f'(>= (- p g) {h}) (>= u 0) (<= v {h*(S-1)})',
                 f'(<= (+ (* {S} p) u) (+ (* {S} g) v))')
        for d in sorted({len(i-j) for i,j in itertools.permutations(self.rows,2)}):
            goal(f'exact sign bypass over {d} exclusive chips per side',
                 f'(>= u {scale*d}) (<= v {(scale-1)*d})','(<= u v)')
        path=self.root/'integer.smt2'
        path.write_text('(set-logic QF_LIA)\n'+''.join(f'(declare-const {v} Int)\n'
            for v in 'p off g y u v f a'.split())+'\n'.join(claims)+'\n')
        log=self.root/'integer.log'
        sec=run(['z3',path],log)
        assert log.read_text().split()==['unsat']*len(claims)
        self.results['checks']['integer']=dict(status="UNSAT",engine="z3 QF_LIA",goals=len(claims),
                                         seconds=sec,smt_sha256=sha(path))
        print(self.name,len(claims),'integer lemmas PASS',flush=True)

    def verify(self):
        self.structure()
        self.digits()
        self.algebra()
        self.controller()
        if self.mode=='fixed':
            self.conventional()
        else:
            self.fold()
        assert self.results['rtl_sha256']==sha(self.rtl)
        self.results['status']='PASS'
        save_json(f'results/proof/{self.name}.json',self.results)


def submitted(name):
    mode='fixed' if name.endswith('fixed') else ('plain' if name=='plain' else 'fold')
    spec='digits' if name.startswith('digits_') else ('tiny' if name.startswith('tiny_') else 'radio')
    q=int(name.split('_')[-1][1:]) if name.split('_')[-1].startswith('q') else 4
    bits=int(name.split('_')[0][1:]) if name.startswith('b') else None
    return Proof(name,'specs/'+spec+'.json',mode,q,bits)


if __name__=='__main__':
    init()
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('names',nargs='*',default=['fold','fixed'])
    args=parser.parse_args()
    for name in args.names:
        submitted(name).verify()

"""Validate the submitted full-precision pipeline against the signed objective.
The layout is an untrusted witness. Reconstruct every mask before checking RTL.
"""
from verify import Proof,init,sha,save_json
from pathlib import Path
import json,collections


def prove():
    init()
    p=Proof('deep','specs/radio.json','fixed',1)
    assert (p.n,p.k,p.w,p.full,p.b)==(32,16,16,16,12)
    ref=json.loads(Path('results/proof/fixed.json').read_text())
    assert ref['status']=='PASS' and ref['spec_sha256']==sha(p.spec)
    assert ref['checker_sha256']==sha('proof/verify.py')
    assert ref['rtl_sha256']==sha('rtl/fixed.v')
    layout=Path('results/deep/layout.json')
    plan=json.loads(layout.read_text())
    Q,H,C=map(plan.get,['quartets','halves','rows'])
    assert (len(Q),len(H),len(C))==(28,24,16)
    for blocks,size,limit in ((Q,4,32),(H,2,28),(C,2,24)):
        assert all(len(w)==size and len(set(w))==size and
                   all(type(i)==int and 0<=i<limit for i in w) for w in blocks)
    for i,row in enumerate(C):
        coeff=collections.Counter(k for h in row for j in H[h] for k in Q[j])
        assert coeff==collections.Counter(p.rows[i])
    # Width bounds at every legal depth, including the discarded shift bit.
    for t in range(1,13):
        before=16*((1<<(t-1))-1)
        assert before<2**15 and 2*before+16<2**16
    raw=p.rtl.read_text()
    assert raw.count('module core(')==1 and raw.count('endmodule')==1
    assert raw.strip().endswith('endmodule')
    base=raw.replace('module core(','module check(').rsplit('endmodule',1)[0]
    code=['  always @* begin assert(ready == !rst); assert(addr == pos); end']
    def claim(x,w,expect):
        code.extend([f"  reg [{w-1}:0] verify_{x};",
                     f"  always @(posedge clk) verify_{x} <= {expect};",
                     f"  always @* assert({x} == verify_{x});"])
    claim('pos',4,'rst ? 0 : (!valid ? pos : (pos == 11 ? 0 : pos + 1))')
    claim('take',4,'rst ? 0 : ((take << 1) | valid)')
    claim('start',4,'(start << 1) | (pos == 0)')
    claim('finish',8,'rst ? 0 : ((finish << 1) | (valid && pos == 11))')
    claim('done',1,'!rst && finish[7]')
    claim('recoded',32,"word ^ {32{pos != 0}}")
    for i,w in enumerate(Q):
        # An explicit small truth table gives the sum independently of the adder.
        bits='{'+','.join('recoded['+str(k)+']' for k in w)+'}'
        for j in range(3):
            lut=sum(((v.bit_count()>>j)&1)<<v for v in range(16))
            code.append(f"  wire [15:0] truth{i}_{j}=16'h{lut:x};")
        claim(f'q{i}',3,'{'+','.join(f'truth{i}_{j}[{bits}]' for j in (2,1,0))+'}')
    for tag,child,w,blocks in [('h','q',4,H),('c','h',5,C)]:
        for i,(l,r) in enumerate(blocks):
            claim(tag+str(i),w,f'{child}{r} + {child}{l}')
    for i in range(16):
        claim('s'+str(i),16,f'!take[3] ? s{i} : c{i} + (start[3] ? 0 : s{i} * 2)')
    # Input labels come directly from row order. Strictly smaller right values
    # win. Equal values retain the left interval. All later levels use both tags.
    for level in range(4):
        for j in range(8>>level):
            def child(i):
                if not level:return f's{i}',f"4'd{i}"
                name=f't{level-1}_{i}'
                return name+'v',name+'i'
            l,il=child(2*j)
            r,ir=child(2*j+1)
            gate=f'finish[{level+4}]'
            tag=f't{level}_{j}'
            idx='winner' if level==3 else tag+'i'
            claim(idx,4,f'!{gate} ? {idx} : (({r} < {l}) ? {ir} : {il})')
            if level<3:claim(tag+'v',16,f'!{gate} ? {tag}v : (({r} < {l}) ? {r} : {l})')
    text=base+'\n'.join(code+['endmodule\n'])
    p.check('step',text,True)
    p.results.update(mode='deep',checker_sha256=sha(__file__),base=sha('proof/verify.py'),
        prerequisite=sha('results/proof/fixed.json'),plan=sha(layout),status='PASS',
        assertions=text.count('assert('),delay=8,quartets=28,halves=24)
    save_json('results/proof/deep.json',p.results)


if __name__=='__main__': prove()

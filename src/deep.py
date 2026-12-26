"""A deeply pipelined full-precision comparator for the supplied radio bank."""
from pathlib import Path
from common import init,save_json
from bank import Bank


def grouping(a):
    """Share four-input partial counts and the identical even-column sums."""
    assert (a.n,a.k,a.w,a.full,a.b)==(32,16,16,16,12)
    positive=[set(i for i in range(32) if (r>>i)&1) for r in a.pos]
    evens=set(range(0,32,2))
    halves=[]
    for i,row in enumerate(positive):
        even,odd=row&evens,row-evens
        # Adjacent rotations share five positive even columns.
        x=set(sorted(even&positive[i^1])[:4])
        # A half-turn and its odd complement split the odd part in two.
        y=odd&positive[i^4]
        assert all(len(t)==4 for t in (x,even-x,y,odd-y))
        halves.append([sorted(x),sorted(even-x),sorted(y),sorted(odd-y)])
    sets=sorted({tuple(q) for row in halves for q in row})
    assert len(sets)==28
    pairs=[[(sets.index(tuple(r[i])),sets.index(tuple(r[i+1]))) for i in (0,2)] for r in halves]
    sums=sorted({tuple(sorted(p)) for r in pairs for p in r})
    assert len(sums)==24
    lanes=[[sums.index(tuple(sorted(p))) for p in r] for r in pairs]
    return dict(quartets=sets,halves=sums,rows=lanes)


def render(plan):
    # Count cells, feedback and each of the four comparisons have their own edge.
    s=["""// Exact full-width 16 x 32 x 12 reference. Ordered minimum, one plane/clock.
// A new input may begin immediately after plane 11. First response at edge 20.
module core(input clk, input rst, input valid, input [31:0] word,
    output ready, output [3:0] addr, output reg done, output reg [3:0] winner);
  reg [3:0] pos;
  reg [3:0] take, start;
  reg [7:0] finish;
  reg [31:0] recoded;
  assign ready = !rst;
  assign addr = pos;
  always @(posedge clk) begin
    if (rst) pos <= 0;
    else if (valid) pos <= (pos == 11) ? 0 : pos + 1'b1;
    take <= rst ? 0 : {take[2:0], valid};
    start <= {start[2:0], pos == 0};
    finish <= rst ? 0 : {finish[6:0], valid && pos == 11};
    done <= !rst && finish[7];
    recoded <= (pos == 0) ? word : ~word;
  end

  // Multicast each registered partial count to all consumers.
"""]
    def addreg(name,w,expr,enable=None):
        s.append(f"  reg [{w-1}:0] {name};")
        cond=f'if ({enable}) ' if enable else ''
        s.append(f"  always @(posedge clk) {cond}{name} <= {expr};")
    for i,v in enumerate(plan['quartets']):
        addreg(f'q{i}',3,' + '.join(f"{{2'b0,recoded[{j}]}}" for j in v))
    for i,(l,r) in enumerate(plan['halves']):
        addreg(f'h{i}',4,f"{{1'b0,q{l}}} + {{1'b0,q{r}}}")
    for i,(l,r) in enumerate(plan['rows']):
        addreg(f'c{i}',5,f"{{1'b0,h{l}}} + {{1'b0,h{r}}}")
    s.append("\n  // Every new query overwrites the previous total on its first digit.")
    nodes=[]
    for i in range(16):
        addreg(f's{i}',16,f"(start[3] ? 16'd0 : {{s{i}[14:0],1'b0}}) + c{i}",'take[3]')
        nodes.append((f's{i}',f"4'd{i}"))
    for level in range(4):
        s.append(f"\n  // Tournament level {level+1}")
        post=[]
        for j,((vl,il),(vr,ir)) in enumerate(zip(nodes[::2],nodes[1::2])):
            name=f't{level}_{j}'
            choose=f"{vl} <= {vr}"
            gate=f'finish[{4+level}]'
            expr=f"({choose}) ? {il} : {ir}"
            if level==3:
                s.append(f"  always @(posedge clk) if ({gate}) winner <= {expr};")
            else:
                addreg(name+'v',16,f"({choose}) ? {vl} : {vr}",gate)
                addreg(name+'i',4,expr,gate)
                post.append((name+'v',name+'i'))
        nodes=post
    return '\n'.join(s+['endmodule\n'])


def emit_deep():
    a=Bank.read('specs/radio.json')
    plan=grouping(a)
    target=Path('rtl/deep.v')
    data=render(plan)
    if not target.exists() or target.read_text()!=data: target.write_text(data)
    save_json('results/deep/layout.json',plan)
    return target


if __name__=='__main__':
    init()
    print(emit_deep())

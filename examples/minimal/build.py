"""Exact residual-function machine for the small ordered bank."""
import sys,math
from pathlib import Path
from collections import Counter
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'src'))
from common import init,sha,save_json
from bank import Bank

init()
a=Bank.read('specs/tiny.json')
assert (a.k,a.n,a.b)==(4,6,3)
distance=a.dist


def advance(signature,t,word):
    d=1<<(a.b-t-1)
    plane=word if t==0 else word^63
    z={i:2*g+(a.pos[i]&plane).bit_count() for i,g in enumerate(signature) if g is not None}
    origin=min(z.values())
    alive={j for j in z if all(d*(z[i]-z[j])+distance[i][j]*(d-1)>=int(i<j) for i in z)}
    assert alive
    return tuple(z[j]-origin if j in alive else None for j in range(a.k))


# Each nonterminal node represents just the future winner function at this
# depth. A forced label needs no more input. The two spare codes are unreachable.
nodes=[(0,(0,)*a.k)]
ids={nodes[0]:0}
rom=[0]*4096
for index,(t,s) in enumerate(nodes):
    assert t<a.b and index<60
    for word in range(64):
        following=advance(s,t,word)
        live=[i for i,v in enumerate(following) if v is not None]
        if len(live)==1:
            val=60+live[0]
        else:
            key=t+1,following
            if key not in ids:
                ids[key]=len(nodes)
                nodes.append(key)
            val=ids[key]
        rom[64*index+word]=val
depths=Counter(t for t,_ in nodes)
assert [depths[t] for t in range(3)]==[1,33,24]
assert all(i<60 for i in ids.values())
table=Path('rtl/tiny_minimum.hex')
table.write_text(''.join(f'{v:02x}\n' for v in rom))
top=Path('rtl/tiny_minimum.v')
top.write_text(f"""// Exact decision states for the 4 x 6 x 3 bank. Run from the project root.
module df_rom(input [11:0] address, output [5:0] value);
  (* rom_style = "block" *) reg [5:0] table_data [0:4095];
  initial $readmemh("rtl/tiny_minimum.hex",table_data);
  assign value=table_data[address];
endmodule

module core(input clk, input rst, input valid, input [5:0] word,
    output ready, output [1:0] addr, output reg done, output reg [1:0] winner);
  reg fresh;
  reg [5:0] token;
  wire [5:0] state=fresh ? 0 : token;
  wire terminal=(&state[5:2]);
  wire [5:0] successor;
  wire [11:0] request={{state,word}};
  df_rom lookup(request,successor);
  assign ready=!rst && !terminal;
  assign addr=(state==0 || terminal) ? 0 : (state<={depths[1]} ? 1 : 2);
  always @(posedge clk) begin
    done<=!rst && terminal;
    if(terminal) winner<=state[1:0];
    if(rst || terminal) fresh<=1;
    else if(valid) fresh<=0;
    if(ready && valid) token<=successor;
  end
endmodule
""")
save_json('results/minimal/generation.json',dict(spec=sha('specs/tiny.json'),generator=sha(__file__),
          rtl=sha(top),rom=sha(table),capacity_bits=6*4096,utilized_bits=6*64*len(nodes),
          states=nodes))
print(len(nodes),'nonterminals; 4 terminal labels; 6 bits')

"""Prefix-optimal retirement on exactly normalized, bounded gaps.

Every row j gets a conjunction over opponents. A per-opponent table of unique
threshold step functions is shared across all j. No dynamic leader table read.
"""
from bank import width
from generate import lit, sl, tree
from retime import rawpath


def certificate(a):
    k,b,s = a.k,a.b,a.parameters(1)['state']
    w = width(b)
    out = [f"""module df_cert(input [{s*k-1}:0] vals, input [{w-1}:0] count,
    output [{k-1}:0] certified);"""]
    shared = {}
    d = a.dist
    for j in range(k):
        rivals=[]
        for i in range(k):
            if i==j:
                continue
            h=d[i][j]
            # For 1 <= t < B the threshold is always strictly positive.
            schedule=tuple(h-((h-int(i<j)) >> (b-t)) for t in range(1,b))
            key=i,schedule
            if key not in shared:
                tag=shared[key]='pass'+str(len(shared))
                parts=[]
                for t,need in enumerate(schedule,1):
                    if t>1 and need==schedule[t-2]:
                        continue
                    test=f"({sl('vals',i,s)} >= {lit(s,need)})"
                    if t>1:
                        test=f"((count >= {lit(w,t)}) && {test})"
                    parts.append(test)
                out.append(f"  wire {tag} = {tree(parts,'|')};")
            rivals.append(shared[key])
        # The invariant guarantees a zero exists. If every other gap
        # satisfies a positive threshold, the unique zero must be j.
        out.append(f"  assign certified[{j}] = {tree(rivals,'&')};")
    return '\n'.join(out+['endmodule\n'])


def bounded_pair(a):
    out,r,s=rawpath(a,1)
    k,n,b,c,iw=a.k,a.n,a.b,a.cw,a.ia
    out+=['endmodule\n',certificate(a),f"""module core(input clk, input rst, input valid, input [{n-1}:0] word,
    output ready, output [{a.pa-1}:0] addr, output reg done, output reg [{iw-1}:0] winner);
  reg [{width(b)-1}:0] count;
  reg [{k*r-1}:0] raw;
  wire [{k*s-1}:0] state;
  wire [{k*r-1}:0] next_raw;
  wire [{k*c-1}:0] costs;
  wire [{k-1}:0] perfect, certified;
  wire [{r-1}:0] unused;
  wire [{iw-1}:0] best;
  wire alone;
  wire first = count == 0;
  df_digit counts(word, first, costs, perfect);
  df_trim trim(raw, state, unused);
  df_advance advance(state, costs, next_raw);
  df_resolve resolve(state, alone, best);
  df_cert test(state, count, certified);
  wire retire = !first && ((|certified) || count == {b});
  assign addr = (count == {b}) ? 0 : count[{a.pa-1}:0];
  assign ready = !rst && !retire;
  always @(posedge clk) begin
    done <= !rst && retire;
    if (retire) winner <= best;
    if (rst || retire) begin
      count <= 0;
      raw <= 0;
    end else if (valid) begin
      count <= count + 1'b1;
      raw <= next_raw;
    end
  end
endmodule
"""]
    return '\n'.join(out)

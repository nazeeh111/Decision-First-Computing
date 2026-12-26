"""Retimed implementation. Keep the unnormalized post-addition vector.
The combinational cut across the registers is translation-validated separately.
"""
from generate import lit, sl, tree, digit, resolve, enc, tournament, full
from bank import width


def rawpath(a,q,prefix_guard=False):
    k,n,b,c,ia = a.k,a.n,a.b,a.cw,a.ia
    par=a.parameters(q)
    s,r=par['state'],par['raw']
    # All ones cannot be a live z. Require enough headroom above the largest cut.
    lastbase=(par['buckets']-1)*q
    r=width(max(2*(par['limit']-1)+a.w+1,lastbase+par['limit']))
    marker=(1<<r)-1
    shift=q.bit_length()-1
    out=[f'// Retimed {k} x {n} x {b}. Registered raw costs, Q={q}.',
         digit(a,prefix_guard),resolve(a,q),
         f"""module df_advance(input [{s*k-1}:0] prior, input [{c*k-1}:0] costs,
    output [{r*k-1}:0] raw);"""]
    for i in range(k):
        v=sl('prior',i,s)
        out.append(f"  assign {sl('raw',i,r)} = {v} == {lit(s,par['dead'])} ? {lit(r,marker)}"
                   f" : {{ {v}, 1'b0 }} + {sl('costs',i,c)};")
    out+=['endmodule\n',f"""module df_trim(input [{r*k-1}:0] raw,
    output [{s*k-1}:0] updated, output [{r-1}:0] base);"""]
    for j in range(par['buckets']-1):
        tests=[f"(raw[{(i+1)*r-1}:{i*r+shift}] == {lit(r-shift,j)})" for i in range(k)]
        out.append(f"  wire occ{j} = {tree(tests,'|')};")
    pri=' '.join(f"occ{j} ? {lit(r,j*q)} :" for j in range(par['buckets']-1))
    if q==1:
        best,_=tournament(a,'exact_min',[sl('raw',i,r) for i in range(k)],r,out)
        out.append(f"  assign base = {best};")
    else:
        out.append(f"  assign base = {pri} {lit(r,lastbase)};")
    for i in range(k):
        out.append(f"  wire [{r-1}:0] diff{i} = {sl('raw',i,r)} - base;")
        out.append(f"  assign {sl('updated',i,s)} = (diff{i} < {lit(r,par['limit'])})"
                   f" ? diff{i}[{s-1}:0] : {lit(s,par['dead'])};")
    return out,r,s


def retimed(a,q,prefix_guard=False):
    k,n,b,c,ia = a.k,a.n,a.b,a.cw,a.ia
    out,r,s = rawpath(a,q,prefix_guard)
    guard="flat" if prefix_guard else "first"
    head="  reg flat;\n" if prefix_guard else ""
    on_reset="      flat <= 1;\n" if prefix_guard else ""
    on_fire="      flat <= flat && ((&word) || !(|word));\n" if prefix_guard else ""
    out+=['endmodule\n',f"""module core(input clk, input rst, input valid, input [{n-1}:0] word,
    output ready, output [{a.pa-1}:0] addr, output reg done, output reg [{ia-1}:0] winner);
  reg [{width(b)-1}:0] count;
{head}  reg [{k*r-1}:0] raw;
  reg [{k-1}:0] match;
  wire [{k*s-1}:0] state;
  wire [{k*r-1}:0] next_raw;
  wire [{k*c-1}:0] costs;
  wire [{k-1}:0] perfect;
  wire [{r-1}:0] unused;
  wire [{ia-1}:0] best;
  wire alone;
  wire first = count == 0;
  df_digit counts(word, first, costs, perfect);
  df_trim trim(raw, state, unused);
  df_advance advance(state, costs, next_raw);
  df_resolve resolve(state, alone, best);
  wire retire = !first && (alone || (|match) || count == {b});
  assign addr = (count == {b}) ? 0 : count[{a.pa-1}:0];
  assign ready = !rst && !retire;
  always @(posedge clk) begin
    done <= !rst && retire;
    if (retire) winner <= (|match) ? ({enc('match',k,ia)}) : best;
    if (rst || retire) begin
      count <= 0;
{on_reset}      raw <= 0;
      match <= 0;
    end else if (valid) begin
      count <= count + 1'b1;
      raw <= next_raw;
{on_fire}      match <= {guard} ? perfect : 0;
    end
  end
endmodule
"""]
    return '\n'.join(out)


def retimed_full(a,policy):
    """Move the same cut for the full-score early baselines."""
    k,t,b,c,ia = a.k,a.full,a.b,a.cw,a.ia
    out=[f'// Retimed full prefixes, {policy}',digit(a),full(a,policy,observe=True),f"""module core(input clk, input rst, input valid, input [{a.n-1}:0] word,
    output ready, output [{a.pa-1}:0] addr, output reg done, output reg [{ia-1}:0] winner);
  reg [{width(b)-1}:0] count;
  reg [{k*t-1}:0] sums;
  reg [{k-1}:0] match;
  wire [{k*t-1}:0] unused, next_sums;
  wire [{k*c-1}:0] costs;
  wire [{k-1}:0] perfect;
  wire [{ia-1}:0] best;
  wire settled;
  wire first = count == 0;
  wire [{a.pa-1}:0] pos = count - 1'b1;
  df_digit counts(word,first,costs,perfect);
  df_full compare(sums,costs,pos,unused,settled,best);"""]
    for i in range(k):
        out.append(f"  assign {sl('next_sums',i,t)} = ({sl('sums',i,t)} << 1) + {sl('costs',i,c)};")
    out.append(f"""  wire retire = !first && (settled || (|match) || count == {b});
  assign addr = (count == {b}) ? 0 : count[{a.pa-1}:0];
  assign ready = !rst && !retire;
  always @(posedge clk) begin
    done <= !rst && retire;
    if (retire) winner <= (|match) ? ({enc('match',k,ia)}) : best;
    if (rst || retire) begin
      count <= 0;
      sums <= 0;
      match <= 0;
    end else if (valid) begin
      count <= count + 1'b1;
      sums <= next_sums;
      match <= first ? perfect : 0;
    end
  end
endmodule
""")
    return '\n'.join(out)

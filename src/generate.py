"""Lower a constant-weight winner objective into synthesizable Verilog-2005."""
from pathlib import Path
import argparse
import json
from bank import Bank, width

MODES = ('fixed', 'sign', 'interval', 'gap', 'pair', 'fold', 'plain', 'pipe')


def sl(name, i, w):
    return f"{name}[{i*w} +: {w}]"


def lit(w, value):
    if not 0 <= value < 1 << w:
        raise ValueError(f"{value} does not fit {w} bits")
    return f"{w}'d{value}"


def tree(items, op):
    if len(items) == 1:
        return items[0]
    mid = (len(items)+1)//2
    return f"({tree(items[:mid], op)} {op} {tree(items[mid:], op)})"


def enc(mask, k, iw):
    return ' '.join(f"{mask}[{i}] ? {lit(iw,i)} :" for i in range(k-1)) + ' ' + lit(iw,k-1)


def outlines(lines):
    return '\n'.join(lines)+'\n\n'


def digit(a, prefix_guard=False):
    """A sign bit is the leading bit of max_positive - x, other bits invert."""
    k, n, w = a.k, a.n, a.cw
    out = [f"""module df_digit(input [{n-1}:0] word, input first,
    output [{k*w-1}:0] costs, output [{k-1}:0] perfect);
  wire [{n-1}:0] bits = first ? word : ~word;"""]
    for i,m in enumerate(a.pos):
        # One unweighted sum per row. Explicitly size each addend.
        terms = [f"{{{{{w-1}{{1'b0}}}}, bits[{j}]}}" if w>1 else f"bits[{j}]"
                 for j in range(n) if m >> j & 1]
        out.append(f"  assign {sl('costs',i,w)} = {tree(terms,'+')};")
        tested='bits' if prefix_guard else 'word'
        out.append(f"  assign perfect[{i}] = (({tested} & {lit(n,a.active)}) == {lit(n,a.active ^ m)});")
    return outlines(out + ["endmodule"])


def update(a, q):
    d = a.parameters(q)
    r,h,s,k,c = d['raw'],d['buckets'],d['state'],a.k,a.cw
    shift = q.bit_length()-1
    out = [f"""// An occupied interval supplies both a translation and a discard threshold.
module df_update(input [{s*k-1}:0] prior, input [{c*k-1}:0] costs,
    output [{s*k-1}:0] updated, output [{r-1}:0] base);
  wire [{k-1}:0] live;"""]
    for i in range(k):
        old = sl('prior',i,s)
        out.append(f"  assign live[{i}] = ({old} != {lit(s,d['dead'])});")
        out.append(f"  wire [{r-1}:0] z{i} = {{{old}, 1'b0}} + {sl('costs',i,c)};")
    for j in range(h-1):
        tests = [f"(live[{i}] & (z{i}[{r-1}:{shift}] == {lit(r-shift,j)}))" for i in range(k)]
        out.append(f"  wire occ{j} = {tree(tests,'|')};")
    pri = ' '.join(f"occ{j} ? {lit(r,j*q)} :" for j in range(h-1))
    out.append(f"  assign base = {pri} {lit(r,(h-1)*q)};")
    for i in range(k):
        out.append(f"  wire [{r-1}:0] rem{i} = z{i} - base;")
        out.append(f"  assign {sl('updated',i,s)} = live[{i}] && rem{i} < {lit(r,d['limit'])}"
                   f" ? rem{i}[{s-1}:0] : {lit(s,d['dead'])};")
    return outlines(out + ['endmodule'])


def resolve(a,q):
    """Any live minimum lies in bucket zero. Resolve only the low bits."""
    d = a.parameters(q)
    s,k,iw = d['state'],a.k,a.ia
    l = q.bit_length()-1
    out = [f"""module df_resolve(input [{k*s-1}:0] vals,
    output alone, output [{iw-1}:0] winner);
  wire [{k-1}:0] live, m{l};"""]
    for i in range(k):
        out.append(f"  assign live[{i}] = ({sl('vals',i,s)} != {lit(s,d['dead'])});")
        out.append(f"  assign m{l}[{i}] = ({sl('vals',i,s)} < {lit(s,q)});")
    out.append(f"  assign alone = (live & (live - {lit(k,1)})) == 0;")
    for u in reversed(range(l)):
        picks = ','.join(f"~vals[{i*s+u}]" for i in reversed(range(k)))
        out.append(f"  wire [{k-1}:0] p{u} = m{u+1} & {{{picks}}};")
        out.append(f"  wire [{k-1}:0] m{u} = |p{u} ? p{u} : m{u+1};")
    out.append(f"  assign winner = {enc('m0',k,iw)};")
    return outlines(out+['endmodule'])


def tournament(a, name, values, w, out, stages=()):
    """Stable balanced minimum tree. Optional cuts after comparison levels."""
    level = 0
    nodes = [(v,lit(a.ia,i)) for i,v in enumerate(values)]
    while len(nodes)>1:
        nxt = []
        level += 1
        for j in range(0,len(nodes),2):
            x,y = nodes[j]
            prefix = f"{name}{level}_{j//2}"
            if j+1 < len(nodes):
                u,v = nodes[j+1]
                out.append(f"  wire {prefix} = {x} <= {u};")
                x,y = f"{prefix} ? {x} : {u}", f"{prefix} ? {y} : {v}"
            for suffix,bits,expr in [('v',w,x),('i',a.ia,y)]:
                reg = prefix+suffix
                if level in stages:
                    out.append(f"  reg [{bits-1}:0] {reg}; always @(posedge clk) {reg} <= {expr};")
                else:
                    out.append(f"  wire [{bits-1}:0] {reg} = {expr};")
            nxt.append((prefix+'v',prefix+'i'))
        nodes = nxt
    return nodes[0]


def full(a,mode,observe=False):
    """Conventional untruncated score state with several stopping policies."""
    k,t,c,iw = a.k,a.full,a.cw,a.ia
    out = [f"""module df_full(input [{k*t-1}:0] prior, input [{k*c-1}:0] costs,
    input [{a.pa-1}:0] pos, output [{k*t-1}:0] updated,
    output settled, output [{iw-1}:0] winner);"""]
    vals = [sl("updated",i,t) for i in range(k)]
    for i,v in enumerate(vals):
        if observe:
            out.append(f"  assign {v} = {sl('prior',i,t)};")
        else:
            out.append(f"  assign {v} = ({sl('prior',i,t)} << 1) + {sl('costs',i,c)};")
    best,idx = tournament(a,'t',vals,t,out)
    out.append(f"  assign winner = {idx};")
    if mode in ('gap','interval','pair'):
        # For remaining r, threshold is h - floor((h - tie_penalty) / 2^r).
        # Use independent residual W, codebook diameter R or exact pair distance.
        dist = a.dist
        out.append(f"  wire [{k-1}:0] ok;")
        if mode == 'pair':
            out.append(f"  wire [{a.pa-1}:0] rem = {lit(a.pa,a.b-1)} - pos;")
        for i,v in enumerate(vals):
            if mode == 'pair':
                tbl = ''.join(f"{lit(iw,j)}: h{i} = {lit(c,dist[j][i])}; " for j in range(k))
                out.append(f"  reg [{c-1}:0] h{i}; always @* begin case (winner) {tbl}"
                           f"default: h{i} = 0; endcase end")
                out.append(f"  wire [{c-1}:0] bias{i} = h{i} - (winner > {lit(iw,i)});")
                out.append(f"  wire [{c-1}:0] need{i} = h{i} - (bias{i} >> rem);")
                test = f"({v} - {best}) >= need{i}"
            else:
                rad = a.w if mode=='interval' else a.radius
                test = f"(winner == {lit(iw,i)}) || (({v} - {best}) >= {lit(t,rad)})"
            out.append(f"  assign ok[{i}] = {test};")
        out.append("  assign settled = &ok;")
    else:
        out.append("  assign settled = 1'b0;")
    return outlines(out+["endmodule"])


def core(a, mode, q):
    """Registered input and registered output. One drain slot for variable length."""
    k,b,c,iw,pa,n = a.k,a.b,a.cw,a.ia,a.pa,a.n
    fold = mode in ('fold','plain')
    s = a.parameters(q)['state'] if fold else a.full
    w = k*s
    fixed = mode in ('fixed','pipe')
    sign = mode not in ('fixed','pipe','plain')
    ready_expr = "!rst" if fixed else "!rst && !retire"
    out = [f"""module core(input clk, input rst, input valid, input [{n-1}:0] word,
    output ready, output [{pa-1}:0] addr, output reg done, output reg [{iw-1}:0] winner);
  reg [{n-1}:0] data;
  reg pending;
  reg [{pa-1}:0] pos;
  reg [{w-1}:0] prior;
  wire [{k*c-1}:0] costs;
  wire [{k-1}:0] perfect;
  wire [{w-1}:0] updated;
  wire settled;
  wire [{iw-1}:0] best;
  wire first = pos == 0;
  wire last = pos == {lit(pa,b-1)};
  df_digit counts(data,first,costs,perfect);"""]
    if fold:
        out += [f"  wire [{a.parameters(q)['raw']-1}:0] unused;",
                "  df_update step(prior,costs,updated,unused);",
                "  df_resolve resolve(updated,settled,best);"]
    else:
        out.append("  df_full step(prior,costs,pos,updated,settled,best);")
    bypass = "first && |perfect" if sign else "1'b0"
    out.append(f"""  wire bypass = {bypass};
  wire retire = pending && (last || settled || bypass);
  wire [{iw-1}:0] decision = bypass ? ({enc('perfect',k,iw)}) : best;
  assign ready = {ready_expr};
  assign addr = pending ? (last ? {lit(pa,0)} : pos + {lit(pa,1)}) : pos;
  always @(posedge clk) begin
    if (rst) begin
      pending <= 0;
      pos <= 0;
      prior <= 0;
    end else begin
      pending <= valid && ready;
      if (valid && ready) data <= word;
      if (pending) begin
        pos <= retire ? {lit(pa,0)} : pos + {lit(pa,1)};
        prior <= retire ? {lit(w,0)} : updated;
      end
    end
  end""")
    if mode == 'pipe':
        levels = (k-1).bit_length()
        cuts = tuple(range(2,levels,2))
        out += [f"  reg [{w-1}:0] totals;", "  always @(posedge clk) if (retire) totals <= updated;"]
        _,idx = tournament(a,"p",[sl('totals',i,s) for i in range(k)],s,out,cuts)
        depth = 1+len(cuts)
        out += [f"  reg [{depth-1}:0] delay;", "  always @(posedge clk) begin",
                "    delay <= rst ? 0 : ((delay << 1) | retire);",
                f"    done <= !rst && delay[{depth-1}];",
                f"    if (delay[{depth-1}]) winner <= {idx};","  end"]
    else:
        out += ["  always @(posedge clk) begin","    done <= !rst && retire;",
                "    if (retire) winner <= decision;","  end"]
    return outlines(out+['endmodule'])


def generate(a,mode,q):
    if mode not in MODES:
        raise ValueError("unknown design")
    tag = (f"// Generated by src/generate.py. {a.k} x {a.n}, signed {a.b} bit, {mode}."
           f" word[0] = first column. MSB plane first.\n")
    return tag + digit(a) + ((update(a,q)+resolve(a,q)) if mode in ('fold','plain')
                             else full(a,mode)) + core(a,mode,q)


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('spec')
    p.add_argument('--mode',choices=MODES+('fast','lift','boundpair'),default='fast')
    p.add_argument('--bits',type=int)
    group=p.add_mutually_exclusive_group()
    group.add_argument('--q',type=int,help='explicit dyadic bucket override')
    group.add_argument('--state-bits',type=int,help='normalized state budget per candidate')
    p.add_argument('-o','--out',type=Path,required=True)
    args = p.parse_args()
    a = Bank.read(args.spec,args.bits)
    q=a.choose(args.state_bits) if args.q is None else args.q
    if args.mode=='boundpair':
        if args.q not in (None,1):
            p.error('boundpair needs Q=1')
        q=1
    a.parameters(q)
    args.out.parent.mkdir(parents=True,exist_ok=True)
    if args.mode=='boundpair':
        from bounded import bounded_pair
        text=bounded_pair(a)
    elif args.mode in ('fast','lift'):
        from retime import retimed
        text=retimed(a,q,args.mode=='lift')
    else:
        text=generate(a,args.mode,q)
    args.out.write_text(text)
    print(json.dumps(dict(a.parameters(q),mode=args.mode),sort_keys=True))

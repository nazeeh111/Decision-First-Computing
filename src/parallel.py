"""Retimed radio implementation using broadcast bucket witnesses.
Each occupied bucket rules out lanes independently. A separate network
determines the common translation needed by the next raw words.
"""
from deep import grouping
from generate import tree,sl


def counts(a):
    p=grouping(a)
    s=['''module df_counts(input [31:0] word, input first,
    output [79:0] costs, output [15:0] perfect);
  wire [31:0] digits = first ? word : ~word;''']
    for i,row in enumerate(p['quartets']):
        c=tree([f"{{2'b0,digits[{k}]}}" for k in row],'+')
        s.append(f'  wire [2:0] q{i} = {c};')
    for i,(x,y) in enumerate(p['halves']):
        s.append(f"  wire [3:0] h{i} = {{1'b0,q{x}}} + {{1'b0,q{y}}};")
    for i,(x,y) in enumerate(p['rows']):
        s.append(f"  assign {sl('costs',i,5)} = {{1'b0,h{x}}} + {{1'b0,h{y}}};")
        s.append(f"  assign perfect[{i}] = word == 32'h{a.active^a.pos[i]:08x};")
    return '\n'.join(s+['endmodule\n'])


def trim():
    s=['''module df_parallel(input [95:0] raw,
    output [15:0] live, output [2:0] bucket, output alone);''']
    for b in range(5):
        hits=[f"(raw[{6*i+5}:{6*i+2}]==4'd{b})" for i in range(16)]
        s.append(f"  wire occ{b} = {tree(hits,'|')};")
    s.append("  assign bucket = "+"".join(f"occ{b} ? 3'd{b} : " for b in range(5))+"3'd5;")
    for i in range(16):
        z=sl('raw',i,6)
        tests=[f"(occ{b} && {z} >= 6'd{13+4*b})" for b in range(5)]
        tests.append(f"({z} >= 6'd33)")
        s.append(f"  assign live[{i}] = !{tree(tests,'|')};")
    # An occupied group and a repeated bit within it represent 1 or 2+.
    s.append('  wire [3:0] some,multi;')
    def multiple(v):
        return tree([f'({v}[{j}] & {v}[{k}])' for j in range(4) for k in range(j)],'|')
    for j in range(4):
        s+=[f"  wire [3:0] g{j} = {sl('live',j,4)};",
            f"  assign some[{j}] = |g{j};",f"  assign multi[{j}] = {multiple('g'+str(j))};"]
    return '\n'.join(s+[f"  assign alone = !(|multi) && !{multiple('some')};",'endmodule\n'])


def advance():
    s=['''module df_offset(input [95:0] raw, input [15:0] live, input [2:0] bucket,
    input [79:0] costs, output [95:0] result);''']
    for i in range(16):
        s+=[f"  wire [5:0] t{i} = {{raw[{6*i+4}:{6*i}],1'b0}} + {sl('costs',i,5)};",
            f"  wire [2:0] hi{i} = t{i}[5:3] - bucket;",
            f"  assign {sl('result',i,6)} = live[{i}] ? {{hi{i},t{i}[2:0]}} : 6'd63;"]
    return '\n'.join(s+['endmodule\n'])


def resolve():
    s=['''module df_winner(input [95:0] raw, input [2:0] bucket, output [3:0] best);
  wire [15:0] front, low0, low1;''']
    for i in range(16):
        s += [f"  assign front[{i}] = (raw[{6*i+5}:{6*i+2}] == {{1'b0,bucket}});",
              f"  assign low1[{i}] = raw[{6*i+1}];",f"  assign low0[{i}] = raw[{6*i}];"]
    s+=['''  wire [15:0] hi = (|(front & ~low1)) ? (front & ~low1) : front;
  wire [15:0] wins = (|(hi & ~low0)) ? (hi & ~low0) : hi;''']
    nodes=[(f'wins[{i}]',f"4'd{i}") for i in range(16)]
    for level in range(4):
        after=[]
        for j,((l,u),(r,v)) in enumerate(zip(nodes[::2],nodes[1::2])):
            k=f'b{level}_{j}'
            s += [f"  wire {k}a = {l} | {r};",f"  wire [3:0] {k}i = {l} ? {u} : {v};"]
            after.append((k+'a',k+'i'))
        nodes=after
    return '\n'.join(s+[f'  assign best = {nodes[0][1]};','endmodule\n'])


def parallel(a):
    assert a.parameters(4)['limit']==13 and a.active==0xffffffff
    return '\n'.join(['// Parallel witness tests and late offset subtraction. Radio 16 x 32 x 12.',
       counts(a),trim(),advance(),resolve(),'''module core(input clk, input rst, input valid, input [31:0] word,
    output ready, output [3:0] addr, output reg done, output reg [3:0] winner);
  reg [3:0] count;
  reg [95:0] raw;
  reg matched;
  wire [79:0] costs;
  wire [15:0] perfect, live;
  wire [2:0] bucket;
  wire alone;
  wire [95:0] result;
  wire [3:0] best;
  wire first = count == 0;
  df_counts counts(word,first,costs,perfect);
  df_parallel witnesses(raw,live,bucket,alone);
  df_offset advance(raw,live,bucket,costs,result);
  df_winner resolve(raw,bucket,best);
  wire retire = !first && (alone || matched || count == 12);
  assign addr = (count == 12) ? 0 : count;
  assign ready = !rst && !retire;
  always @(posedge clk) begin
    done <= !rst && retire;
    if (retire) winner <= best;
    if (rst || retire) begin
      count <= 0;
      raw <= 0;
      matched <= 0;
    end else if (valid) begin
      count <= count + 1'b1;
      raw <= result;
      matched <= first && |perfect;
    end
  end
endmodule
'''])

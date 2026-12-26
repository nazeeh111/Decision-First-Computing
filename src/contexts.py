"""Decision feedback retimed through four or five independent slots.

A synchronous memory issues exactly one request per accepted plane. A terminal
slot is reassigned on its next visit. Completion IDs allow out-of-order returns.
"""
from pathlib import Path
from bank import Bank
from bounded import certificate
from generate import resolve,sl,tree
from parallel import counts
from retime import rawpath

DEPTH={'interleaved':4,'refined':5,'normalized':4,'wide':5,'ordered':5}


def correction():
    s=['module df_refine(input [63:0] coarse, output [63:0] exact);']
    for j in range(3):
        group=[f"({sl('coarse',i,4)} == 4'd{j})" for i in range(16)]
        s.append(f"  wire occ{j} = {tree(group,'|')};")
    s.append("  wire [1:0] low = occ0 ? 2'd0 : occ1 ? 2'd1 : occ2 ? 2'd2 : 2'd3;")
    for i in range(16):
        s.append(f"  wire [3:0] gap{i} = {sl('coarse',i,4)} - low;")
        s.append(f"  assign {sl('exact',i,4)} = gap{i} < 4'd10 ? gap{i} : 4'd15;")
    return '\n'.join(s+['endmodule\n'])


def wide_modules():
    # Control design. All 16-bit prefixes continue around the feedback cycle,
    # including those belonging to impossible candidates. Only the predicates
    # use gaps capped at H. A pair of tree levels computes each local minimum.
    add=['module df_acc(input [255:0] prior, input [79:0] costs, output [255:0] updated);']
    for i in range(16):
        add.append(f"  assign {sl('updated',i,16)} = ({sl('prior',i,16)} << 1) + {sl('costs',i,5)};")
    def minimum(s,name,source,start):
        for i in range(2):
            x,y=[sl(source,2*i+start+j,16) for j in (0,1)]
            s.append(f"  wire [15:0] {name}_{i} = {x} <= {y} ? {x} : {y};")
        s.append(f"  wire [15:0] {name} = {name}_0 <= {name}_1 ? {name}_0 : {name}_1;")
    local=['module df_local(input [255:0] totals, output [63:0] minima);']
    for m in range(4):
        minimum(local,'m'+str(m),'totals',4*m)
        local.append(f"  assign {sl('minima',m,16)} = m{m};")
    settle=['module df_compare(input [255:0] totals, input [63:0] minima, output [63:0] gaps);']
    minimum(settle,'lowest','minima',0)
    for i in range(16):
        settle.append(f"  wire [15:0] d{i} = {sl('totals',i,16)} - lowest;")
        settle.append(f"  assign {sl('gaps',i,4)} = d{i} < 16'd10 ? d{i}[3:0] : 4'd15;")
    return ['\n'.join(x+['endmodule\n']) for x in (add,local,settle)]


def ordered():
    # The datapath and the synchronous source retain their complete bindings.
    # Only the destination of a tagged response changes.
    data=emit_text('refined')
    call='  core engine(clk,rst,step,looping,word,read,request,done,winner,tag);'
    assert data.count(call)==1
    data=data.replace(call,"""  wire complete;
  wire [3:0] value;
  wire [5:0] index;
  core engine(clk,rst,step,looping,word,read,request,complete,value,index);
  df_order responses(clk,rst,step,complete,value,index,done,winner,tag);""")
    return data+"""
// Return in request order. The delay bound of 62 enabled edges fits 64 IDs.
module df_order(input clk, input rst, input step, input complete, input [3:0] value,
    input [5:0] index, output reg done, output reg [3:0] winner, output reg [5:0] tag);
  reg [63:0] present;
  reg [255:0] answers;
  reg [5:0] head;
  reg parked;
  wire available = present[head];
  wire commit = parked || complete;
  wire [63:0] insert = commit ? (64'd1 << index) : 0;
  wire [63:0] remove = 64'd1 << head;
  // A disabled cycle holds the engine's tag and answer. Save its valid pulse.
  always @(posedge clk) begin
    done <= !rst && step && available;
    if (rst) begin
      head <= 0;
      present <= 0;
      parked <= 0;
    end else begin
      parked <= !step && commit;
      if (step) begin
        present <= (present & ~remove) | insert;
        if (available) begin
          winner <= answers[head*4+:4];
          tag <= head;
          head <= head+1'b1;
        end
      end
    end
  end
  genvar i;
  generate for (i=0;i<64;i=i+1) begin : store
    always @(posedge clk)
      if (!rst && step && commit && index==i) answers[i*4+:4] <= value;
  end endgenerate
endmodule
"""


def emit_text(name):
    if name=='ordered':return ordered()
    a=Bank.read('specs/radio.json')
    assert a.parameters(4)['limit']==13 and a.active==0xffffffff
    depth=DEPTH[name]
    tight=name!='interleaved'
    wide=name=='wide'
    raw,r,w=rawpath(a,1 if name=='normalized' else 4)
    assert r==6 and w==4
    # Keep the requested advance and trim modules from the checked datapaths.
    modules=[f'// {name}, {depth} interleaved contexts, synchronous input, 6-bit completion IDs.',
        counts(a)]
    modules += wide_modules() if wide else raw[3:]+['endmodule\n']
    modules.append(resolve(a,1 if tight else 4))
    if name=='refined': modules.append(correction())
    if tight: modules.append(certificate(a))
    mid="""
  reg v4;
  reg [63:0] g4;
  reg [3:0] p4;
  reg [5:0] t4;
  wire [63:0] corrected;
  wire [15:0] certified;
  df_refine fine(g3,corrected);
  df_cert test(g4,p4,certified);
  df_resolve choose(g4,alone,best);
  wire terminal = (p4 == 12) || (|certified);""" if tight else """
  reg match2,match3;
  df_resolve choose(g3,alone,best);
  wire terminal = (p3 == 12) || match3 || alone;"""
    clocks="""      v4 <= v3;
      if (v3) begin
        t4 <= t3;
        p4 <= p3;
        g4 <= corrected;
      end""" if tight else """      match2 <= first1 && (|perfect);
      match3 <= match2;"""
    if name=='normalized':
        mid="""
  wire [15:0] certified;
  df_cert test(g3,p3,certified);
  df_resolve choose(g3,alone,best);
  wire terminal = (p3 == 12) || (|certified);"""
        clocks=''
    if wide:
        mid=mid.replace('df_refine fine(g3,corrected);',"""reg [63:0] local3;
  reg [255:0] full4;
  df_compare fine(g3,local3,corrected);""")
        clocks=clocks.replace('g4 <= corrected;',"""g4 <= corrected;
        full4 <= g3;""")
    flush='      v4 <= 0;\n' if depth==5 else ''
    path="""  df_acc add(g1,costs,next_raw);
  df_local trim(raw2,trimmed);""" if wide else """  df_advance add(g1,costs,next_raw);
  df_trim trim(raw2,trimmed,unused);"""
    g3_load="g3 <= raw2;\n        local3 <= trimmed;" if wide else "g3 <= trimmed;"
    feedback='full4' if wide else 'g'+str(depth-1)
    j=depth-1
    modules.append(f"""module core(input clk, input rst, input step, input looping, input [31:0] word,
    output read, output [7:0] request, output reg done, output reg [3:0] winner,
    output reg [5:0] tag);
  reg [5:0] cursor, saved_tag, t1, t2, t3;
  reg [3:0] saved_pos, p1, p2, p3;
  reg [{255 if wide else 63}:0] saved, g1, g3;
  reg [{255 if wide else 95}:0] raw2;
  reg active, v1, v2, v3;
  wire accepting = looping || cursor[5:4] == 0;
  wire [5:0] issuing = active ? saved_tag : cursor;
  wire [3:0] address = active ? saved_pos : 0;
  assign request = {{issuing[3:0],address}};
  assign read = step && !rst && (active || accepting);

  wire [79:0] costs;
  wire [15:0] perfect;
  wire first1 = p1 == 0;
  wire [{255 if wide else 95}:0] next_raw;
  wire [63:0] trimmed;
  wire [5:0] unused;
  wire [3:0] best;
  wire alone;
  df_counts counts(word,first1,costs,perfect);
{path}
{mid}

  always @(posedge clk) begin
    done <= !rst && step && v{j} && terminal;
    if (rst) begin
      cursor <= 0;
      active <= 0;
      v1 <= 0;
      v2 <= 0;
      v3 <= 0;
{flush}    end else if (step) begin
      // A read and the metadata for its answer cross the same edge.
      if (read && !active) cursor <= cursor + 1'b1;
      v1 <= read;
      if (read) begin
        t1 <= issuing;
        p1 <= address;
        g1 <= active ? saved : 0;
      end
      v2 <= v1;
      if (v1) begin
        t2 <= t1;
        p2 <= p1 + 1'b1;
        raw2 <= next_raw;
      end
      v3 <= v2;
      if (v2) begin
        t3 <= t2;
        p3 <= p2;
        {g3_load}
      end
{clocks}
      active <= v{j} && !terminal;
      if (v{j}) begin
        saved_tag <= t{j};
        saved_pos <= p{j};
        saved <= {feedback};
        tag <= t{j};
        winner <= best;
      end
    end
  end
endmodule

module resident(input clk, input rst, input wr, input [7:0] waddr, input [31:0] wdata,
    input step, input looping, output done, output [3:0] winner, output [5:0] tag);
  reg [31:0] ram [0:255];
  reg [31:0] word;
  wire read;
  wire [7:0] request;
  always @(posedge clk) begin
    if (rst && wr) ram[waddr] <= wdata;
    if (read) word <= ram[request];
  end
  core engine(clk,rst,step,looping,word,read,request,done,winner,tag);
endmodule
""")
    return '\n'.join(modules)


def emit(name):
    path=Path('rtl',name+'.v')
    data=emit_text(name)
    if not path.exists() or path.read_text()!=data: path.write_text(data)
    return path


if __name__=='__main__':
    from common import init
    init()
    for key in DEPTH:print(emit(key))

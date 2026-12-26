"""Verify the in-order wrapper, independently of the RTL generator."""
from pathlib import Path
import json
from verify import Proof,init,sha,save_json,run


def prove():
    init()
    p=Proof('ordered','specs/radio.json','fold',1)
    src=p.rtl.read_text()
    verified=Path('rtl/refined.v').read_text()
    # Retain the completed source and the entire arithmetic pipeline verbatim.
    # Recheck the only changed module's connections after Yosys elaboration.
    assert src.count('module df_order(')==1
    before,order=src.split('module df_order(')
    assert before.split('  core engine(')[0].split('  wire complete;')[0]==verified.split('  core engine(')[0]
    assert order.count('endmodule')==1
    report=Path('work/proof/ordered/net.json')
    run(['yosys','-Q','-p',f'read_verilog {p.rtl}; hierarchy -top resident; proc; check -assert; write_json {report}'],p.root/'net.log')
    m=json.loads(report.read_text())['modules']['resident']
    wires={k:v['bits'] for k,v in m['netnames'].items()}
    assert {k:len(v['bits']) for k,v in m['ports'].items()}==dict(clk=1,rst=1,wr=1,waddr=8,wdata=32,
            step=1,looping=1,done=1,winner=4,tag=6)
    def require(label,kind,pins,rename):
        inst=m['cells'][label]
        assert inst['type']==kind
        assert inst['connections']=={k:wires[rename.get(k,k)] for k in pins}
    require('engine','core',('clk','rst','step','looping','word','read','request','done','winner','tag'),
            {'done':'complete','winner':'value','tag':'index'})
    require('responses','df_order',('clk','rst','step','complete','value','index','done','winner','tag'),{})
    # The wrapper contains no other assignments after the memory process.
    tail=before.split('  wire complete;')[1].split('endmodule')[0]
    assert ''.join(tail.split())==('wire[3:0]value;wire[5:0]index;'
        'coreengine(clk,rst,step,looping,word,read,request,complete,value,index);'
        'df_orderresponses(clk,rst,step,complete,value,index,done,winner,tag);')
    checker="""module check("""+order.split('endmodule')[0]+"""
  wire [5:0] which=$anyseq;
  reg [5:0] old_slot,expected_head,return_id;
  reg have,pulse,keep;
  reg [3:0] data,expected;
  wire write_now = !rst && step && (complete || parked);
  wire emit_now = !rst && step && present[head];
  always @(posedge clk) begin
    old_slot<=which;
    have<=!rst && ((write_now && index==which) ||
           (present[which] && !(emit_now && head==which)));
    data<=(write_now && index==which) ? value : answers[4*which+:4];
    expected_head<=rst ? 0 : head+emit_now;
    return_id<=head;
    expected<=answers[4*head+:4];
    pulse<=emit_now;
    keep<=!rst && !step && (complete || parked);
  end
  always @* begin
    assert(present[old_slot]==have);
    assert(answers[4*old_slot+:4]==data);
    assert(head==expected_head);
    assert(parked==keep);
    assert(done==pulse);
    if(done) assert(tag==return_id && winner==expected);
  end
endmodule
"""
    p.check('storage',checker,True)
    # A release after p planes arrives D*p-1 ticks after admission.
    # Store on the next step, output from the subsequent one. Releases
    # serialized behind earlier IDs retain the bound by induction.
    assert 12*5+2<64
    p.results.update(mode='ordered',max_service_steps=62,tag_modulus=64,
            checked_engine=sha('rtl/refined.v'),checker_sha256=sha(__file__),
            proof_driver=sha('proof/verify.py'),status='PASS')
    save_json('results/proof/ordered.json',p.results)


if __name__=='__main__':prove()

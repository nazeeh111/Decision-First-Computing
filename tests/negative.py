"""Negative controls. Every mutation must fail its intended semantic check."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'proof'))
from verify import Proof,init,save_json,sha

def challenge(code,original,replacement,focus,base='fold'):
    root=Path('work/negative')
    root.mkdir(exist_ok=True,parents=True)
    text=Path('rtl/'+base+'.v').read_text()
    assert original in text
    path=root/(code+'.v')
    path.write_text(text.replace(original,replacement,1))
    p=Proof('negative_'+code,'specs/radio.json',base,4,source=path)
    obj=dict(original=original,mutant=replacement,sha256=sha(path),check=focus)
    if focus=='tournament':
        p.structure()
        try:
            p.conventional()
        except (AssertionError,KeyError):
            return dict(obj,status='rejected',witness='ordered tree check')
        raise AssertionError('corrupt unsigned minimum was accepted')
    if focus=='controller':
        p.structure()
    try:
        if focus=='encode':
            p.digits()
        elif focus=='controller':
            p.controller()
        else:
            p.fold()
    except RuntimeError:
        log=(p.root/(focus+'.log')).read_text()
        assert 'SAT proof finished - model found: FAIL!' in log and 'proof did fail' in log,log[-1000:]
        return dict(obj,status='rejected',witness='SAT counterexample',log=sha(p.root/(focus+'.log')))
    raise AssertionError('accepted mutant '+code)


if __name__=='__main__':
    init()
    rows={}
    for record in [
        ('signed','first ? word : ~word','first ? ~word : ~word','encode'),
        ('discard',"rem0 < 6'd13","rem0 < 6'd12",'translation'),
        ('tie',"m0[0] ? 4'd0","m0[0] ? 4'd1",'resolve'),
        ('stall','pending <= valid && ready;','pending <= ready;','controller'),
        ('stable','updated[0 +: 16] <= updated[16 +: 16]','updated[0 +: 16] < updated[16 +: 16]','tournament','fixed'),
    ]:
        rows[record[0]]=challenge(*record)
        print(record[0],rows[record[0]]['witness'],flush=True)
    save_json('results/negative.json',rows)

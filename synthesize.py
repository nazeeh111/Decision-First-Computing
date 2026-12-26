"""Emit the original bucket and full reference together and check both instances."""
from pathlib import Path
import argparse,json,sys,tempfile
ROOT=Path(__file__).resolve().parent
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'proof')]
from common import init,sha,save_json,run
from bank import Bank
from generate import generate
from verify import Proof


def checked_pair(spec,q=None,map_fpga=False):
    # Copy the specification once. User-supplied paths never enter a CAD script.
    raw=spec.read_bytes()
    root=Path('work/verified')
    root.mkdir(exist_ok=True)
    out=Path(tempfile.mkdtemp(prefix='bank-',dir=root)).resolve().relative_to(ROOT)
    print('Building in',out,flush=True)
    snapshot=out/'input.json'
    snapshot.write_bytes(raw)
    a=Bank.read(snapshot)
    q=a.choose() if q is None else q
    spec_info=a.parameters(q)
    checked={}
    for mode in ('fixed','fold'):
        rtl=out/(mode+'.v')
        rtl.write_text(generate(a,mode,q))
        p=Proof(mode,snapshot,mode,q,source=rtl)
        p.root=out/('check-'+mode)
        p.root.mkdir()
        p.structure()
        p.digits()
        p.algebra()
        p.controller()
        if mode=='fold':
            p.fold()
        else:
            p.conventional()
        assert p.results['spec_sha256']==sha(snapshot)
        assert p.results['rtl_sha256']==sha(rtl)
        assert p.w==a.w and p.h==a.radius and p.full==a.full
        p.results['status']='PASS'
        save_json(p.root/'record.json',p.results)
        entry={'rtl':rtl.name,'rtl_sha256':sha(rtl),
               'record':(p.root/'record.json').relative_to(out).as_posix(),
               'record_sha256':sha(p.root/'record.json')}
        if map_fpga:
            net=out/(mode+'.json')
            script=f'read_verilog {rtl}; synth_ice40 -top core -json {net}; check -assert; stat'
            run(['yosys','-Q','-p',script],out/(mode+'-synthesis.log'),timeout=3600)
            entry.update(net=net.name,net_sha256=sha(net))
        checked[mode]=entry
    # The last file is the success marker. A failed attempt has no such file.
    receipt=dict(status='PASS',objective='argmax_bipolar',tie='lowest_index',
                 exponent=a.n*a.b,spec_sha256=sha(snapshot),parameters=spec_info,instances=checked,
                 checker=sha('proof/verify.py'),generator=sha('src/generate.py'),
                 contract=sha('proof/PROOF.md'),driver=sha(__file__),
                 scope='RTL composition under proof/PROOF.md. Optional FPGA mapping is separate.')
    save_json(out/'verified.json',receipt)
    print('PASS both emitted RTL instances for all 2^'+str(a.n*a.b)+' vectors')
    print('Receipt',out/'verified.json')
    return out


if __name__=='__main__':
    if not __debug__: raise RuntimeError('assertions required')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('spec',type=Path)
    p.add_argument('--q',type=int,help='optionally override the selected dyadic bucket')
    p.add_argument('--map',action='store_true',help='also synthesize the two designs for iCE40')
    opts=p.parse_args()
    path=opts.spec.resolve()
    init()
    checked_pair(path,opts.q,opts.map)

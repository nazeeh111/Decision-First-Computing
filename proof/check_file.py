"""Validate an emitted original-placement instance, directly from its specification."""
import argparse,json,itertools,re
from pathlib import Path
from verify import init,Proof


def default_q(spec):
    rows=[set(j for j,c in enumerate(row) if c=='1') for row in json.loads(spec.read_text())['rows']]
    diameter=max(len(s-t) for s,t in itertools.permutations(rows,2))
    choices=[q for q in [1,2,4,8,16,32,64] if diameter+q<=2**diameter.bit_length()]
    return max(choices)


if __name__=='__main__':
    init()
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('spec',type=Path)
    parser.add_argument('rtl',type=Path)
    parser.add_argument('--mode',choices=['fold','plain','fixed'],default='fold')
    parser.add_argument('--q',type=int,help='override for nondefault bucket sizing')
    parser.add_argument('--bits',type=int)
    args=parser.parse_args()
    if not re.fullmatch('[a-zA-Z0-9_-]+',args.rtl.stem):
        parser.error('use a simple alphanumeric design name')
    q=default_q(args.spec) if args.q is None else args.q
    obj=Proof('user_'+args.rtl.stem,args.spec,args.mode,q,args.bits,args.rtl)
    obj.verify()

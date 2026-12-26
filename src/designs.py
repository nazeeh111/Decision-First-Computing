"""Names shared between the reproducibility drivers."""
from pathlib import Path
from bank import Bank
from generate import generate, MODES

PRIMARY = list(MODES) + ["q1","q2","q8","q16"]
TRANSFER = ['digits_'+m for m in ('fixed','pair','fold','q1')]
WIDTHS = [f"b{b}_{m}" for b in (8,16) for m in ('fixed','pair','fold')]


def config(name):
    spec = 'radio'
    bits = None
    if '_' in name:
        pre, name = name.split('_',1)
        if pre.startswith('b') and pre[1:].isdigit():
            bits = int(pre[1:])
        else:
            spec = pre
    # Same exact prefix stopping policy. Q=1 uses compact normalized state
    # in place of full prefix integers. The schedule oracle is unchanged.
    if name=='parallel':
        mode,q='fast',4
    elif name=='boundpair':
        mode,q='rtpair',1
    elif name.startswith('q') and name[1:].isdigit():
        mode,q = 'fold',int(name[1:])
    else:
        mode,q = name,4
    return Bank.read('specs/'+spec+'.json',bits), mode, q


def emit(name):
    if name=='deep':
        from deep import emit_deep
        return emit_deep()
    bank,mode,q = config(name)
    path = Path(f'rtl/{name}.v')
    if name=='parallel':
        from parallel import parallel
        text=parallel(bank)
    elif mode=='rtpair' and q==1:
        from bounded import bounded_pair
        text=bounded_pair(bank)
    elif mode in ('rtgap','rtpair','rtsign'):
        from retime import retimed_full
        text=retimed_full(bank,mode[2:])
    elif mode=='rtmin':
        from retime import retimed
        text=retimed(bank,1)
    elif mode in ('fast','lift'):
        from retime import retimed
        text=retimed(bank,q,mode=='lift')
    elif mode in ('stream','buffer','bufref'):
        from stream import streamed
        text=streamed(bank,mode)
    else:
        text = generate(bank,mode,q)
    if not path.exists() or path.read_text()!=text:
        path.write_text(text)
    return path

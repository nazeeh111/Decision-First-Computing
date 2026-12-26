"""Compare decision certificates, alternative whole-plane orders and a foresight bound."""
from pathlib import Path
import collections, itertools, sys, json, math
from sim import readcases
from bank import Bank, exact_stop
from common import init, save_json
from vectors import prefixes,stop_lengths,tx

def costs(a,d,winner,words):
    p=a.pos
    lead=p[winner]
    # Each entry is how much of the full-cost margin one must give up if
    # plane j becomes unknown, for an adversary trying to favor row i.
    v=[u if j==0 else ~u for j,u in enumerate(words)]
    effects=[]
    budget=[]
    for i,row in enumerate(p):
        if i==winner:
            continue
        h=d[winner][i]
        gain=[((row&u).bit_count()-(lead&u).bit_count()+h)<<(a.b-1-j)
              for j,u in enumerate(v)]
        cap=sum(gain)-h*((1<<a.b)-1)-int(i<winner)
        assert cap>=0 and min(gain)>=0
        effects.append(gain)
        budget.append(cap)
    return budget,list(zip(*effects))


def length(terms,order):
    cap,columns=terms
    unmet=[sum(t)-b for t,b in zip(zip(*columns),cap)]
    for t,j in enumerate(order,1):
        unmet=[x-y for x,y in zip(unmet,columns[j])]
        if max(unmet)<=0:
            return t
    raise ValueError('reference decision inconsistent with full input')


def offline_min(terms,upper):
    # Exact maximum number of omitted columns under simultaneous budgets.
    # Try cheap omissions first. Once a superset is impossible prune its branch.
    cap,cols=terms
    n=len(cols)
    saved=n-upper
    def walk(idx,kept,budget):
        nonlocal saved
        if kept+idx+1<=saved:
            return
        if idx<0:
            saved=max(saved,kept)
            return
        b=[x-y for x,y in zip(budget,cols[idx])]
        if min(b)>=0:
            walk(idx-1,kept+1,b)
        walk(idx-1,kept,budget)
    walk(n-1,0,cap)
    return n-saved


def compare(spec,limit):
    a=Bank.read(f'specs/{spec}.json')
    name='fold' if spec=='radio' else spec+'_fold'
    groups=json.loads(Path('results/'+spec+'.json').read_text())['groups']
    d=a.dist
    by_id={g['group']:k for k,g in groups.items()}
    seq=list(range(a.b))
    # The sign plane is read first. Only the second address is data-dependent.
    orders={j:[0,j]+[i for i in seq[1:] if i!=j] for j in seq[1:]}
    learn=collections.defaultdict(collections.Counter)
    n=collections.Counter()
    tests=collections.defaultdict(list)
    for group,w,_,words in readcases(name,2*limit):
        # Coarse proxy available from the sign plane, not the true label.
        key=min(4,min((words[0]&m).bit_count() for m in a.pos))
        terms=costs(a,d,w,words)
        if n[group]<limit:
            for j,order in orders.items():
                learn[key][j]+=length(terms,order)
        else:
            tests[by_id[group]].append((terms,key,words))
        n[group]+=1
    choice={key:min(hist,key=hist.get) for key,hist in learn.items()}
    rows={}
    for group,items in tests.items():
        hist=collections.Counter()
        for terms,key,words in items:
            p=length(terms,seq)
            opt=offline_min(terms,p)
            brute=prefixes(a,words,a.pos,d)
            assert p==next(i for i,h in enumerate(brute,1) if exact_stop(h,d,a.b-i))
            ca=length(terms,orders[choice.get(key,1)])
            rev=length(terms,seq[::-1])
            assert opt<=min(p,ca,rev)
            hist.update(dict(n=1,msb=p,lsb=rev,adaptive=ca,oracle=opt,oracle_better=int(opt<p)))
        rows[group]=dict(hist)
    return dict(rows=rows,second_plane_zero_based=choice,train_per_group=limit)


def pedestal():
    # Equal positive offset, one-unit class separation, exact answer on plane two.
    a=Bank.read('specs/radio.json')
    d=a.dist
    for b in (8,12,16):
        bank=Bank(a.masks,a.n,b)
        for i in range(a.k):
            x=[(1<<(b-2))-int(sign<0) for sign in tx(a,i)]
            p=prefixes(bank,bank.planes(x),bank.pos,d)
            lens=stop_lengths(bank,p,d,bank.radius,bank.w)
            assert max(bank.scores(x))==bank.scores(x)[i] and lens['pair']==2 and lens['fold']==b
    return dict(index=0,x=[1024 if t>0 else 1023 for t in tx(a,0)],
                pair=2,fold=12,checked_widths=[8,12,16],checked_winners=16)


def lower_bound():
    bank=Bank.read('specs/radio.json')
    sensitive=[]
    for t in range(bank.b):
        num=0
        for i in range(bank.n):
            x=[0]*bank.n
            x[i]=-(1<<(bank.b-1)) if t==0 else (1<<(bank.b-1-t))
            s=bank.scores(x)
            num+=s[0]!=max(s)
        sensitive.append(num)
    assert sum(sensitive)==192 and min(sensitive)>0
    return dict(zero_vector_sensitivity=sum(sensitive),per_plane=sensitive)


if __name__=='__main__':
    init()
    data=dict(radio=compare('radio',64),digits=compare('digits',256),
              adversary=pedestal(),lower=lower_bound())
    save_json('results/limits.json',data)
    print(json.dumps(data,indent=1))

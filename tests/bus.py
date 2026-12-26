"""Check the complete measured source-pin traces and all supply-rate equations offline."""
from pathlib import Path
import csv,hashlib,json,math,sys,zipfile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'bench'))
from report import get
from common import init,sha


def vector(rows,words,answer,n,demand,group):
    # An independent consumer, tracking the last word placed on the registered bus.
    sent=0; valid_prev=False; last=None; elapsed=0
    for line in rows:
        g,r,v,u,req,pos,done,idx=line.split()
        assert int(g)==group and int(r)==0
        valid=bool(int(v))
        if valid:
            assert sent<len(words)
            last=words[sent]
            sent+=1
        assert last==int(u,16),'unissued data on held bus'
        elapsed+=1
        if int(done):
            assert not int(req) and int(idx)==answer
            assert elapsed==(2*n if demand else n+1)
            assert sent==n+(not demand and n<len(words))
            assert valid==(not demand and n<len(words))
            return sent,elapsed
        assert int(req)==1 and int(pos)==sent-int(valid)
        assert valid==(not valid_prev or not demand)
        valid_prev=valid
    raise AssertionError('truncated query')


def verify(source):
    book=get('results/radio.json')
    group=book['groups']['noise100']['group']
    labels={'fast':'fold','demand_fast':'fold','boundpair':'pair','rtmin':'q1','rtpair':'pair'}
    qs=[]
    for line in Path('work/radio/cases.txt').read_text().splitlines():
        r=line.split()
        if int(r[0])==group: qs.append(r)
    assert len(qs)==3500
    for name,col in labels.items():
        report=get('results/resident/'+name+'/prefetch.json')
        idx=2+book['columns'].index(col)
        text=source.read('work/source/'+name+'/prefetch.txt')
        assert hashlib.sha256(text).hexdigest()==report['trace']
        rows=iter(text.decode().splitlines())
        assert next(rows)=='-1 1 0 0 0 0 0 0'
        assert next(rows)=='-1 0 0 0 1 0 0 0'
        issued=cycles=0
        for i,r in enumerate(qs[-1:]+qs):
            words=[int(x,16) for x in r[-12:]]
            n,t=vector(rows,words,int(r[1]),int(r[idx]),name=='demand_fast',0 if i else -1)
            if i: issued+=n; cycles+=t
        assert list(rows)==['-1 0 1 '+qs[0][-12]+' 1 0 0 0']
        assert issued==report['words'] and cycles==report['libmap']['cycles']==report['chips']['cycles']
    # Negative control. Substitute an unissued suffix on a legal cancellation edge.
    try:
        vector(iter(['0 0 1 3 1 0 0 0','0 0 0 7 0 0 1 0']),[3,7],0,1,True,0)
    except AssertionError as e:
        assert str(e)=='unissued data on held bus'
    else:
        raise AssertionError('Incorrect data hold was not detected')
    print('Verified all 17500 charged query traces and warmup/wrap words. Bad held data rejected.')


def supply():
    rec=get('results/supply.json')
    assert rec['status']=='PASS' and rec['model']==sha('bench/supplier.py')
    systems={r['name']:r for r in csv.DictReader(open('results/resident.csv'))}
    rows=list(csv.DictReader(open('results/supply.csv')))
    assert len(rows)==66 and len(rec['checks'])==6
    for r in rows:
        v=systems[r['name']]; cap=float(r['supplier_Mwords_s'])
        f=float(r['clock_MHz']); assert abs(float(v['mhz_median'])-f)<1e-7
        load=math.ceil(192*f/min(f,cap)-1e-9)
        cost=float(v['loaded_slots'])-12
        assert load==int(r['batch_write_slots'])
        assert abs(f/(cost+load/16)-float(r['integer_slots_Mquery_s']))<1e-6
        assert abs(1/(cost/f+12/min(f,cap))-float(r['ideal_Mquery_s']))<1e-6
        if cap==rec['rate']:
            test=rec['checks'][r['name']]
            assert test['queries']==208 and test['status']=='PASS'
            assert test['write_slots']==load
            assert test['original']==get(f"results/resident/{r['name']}/test.json")['stim']
    b,p=systems['fast'],systems['pipe']
    root=12/(float(b['loaded_slots'])/float(b['mhz_median'])-(float(p['loaded_slots'])-12)/float(p['mhz_median']))
    assert abs(root-rec['threshold_Mwords_s'])<1e-5
    print('Verified six rate-limited RTL schedules and 66 supplier sensitivity rows.')


if __name__=='__main__':
    if not __debug__: raise RuntimeError('enable assertions')
    init()
    with zipfile.ZipFile('output/implementation-evidence.zip') as z:
        verify(z)
    supply()

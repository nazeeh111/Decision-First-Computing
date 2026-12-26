"""Vector figures and source tables for the register placement comparison."""
import json,csv,math,sys
from pathlib import Path
from figures import Fig,INK,TEAL,GREY,WHITE,SEA,GRID,FILL,TAN,RUST,BLUE,font,bold,ROOT

out=ROOT/'paper/tables'
get=lambda p:json.loads((ROOT/p).read_text())
csvdata=lambda n:list(csv.DictReader((ROOT/'results'/n).open()))
names=['deep','wide','normalized','interleaved','refined','ordered']
labels=dict(deep='Deep pipeline',wide='Full-width pair',normalized='Direct minimum',
            interleaved='Bucket',refined='Refined',ordered='In order')
colors=dict(deep=BLUE,wide=GREY,normalized=GREY,interleaved=TEAL,refined=TEAL,ordered=RUST)


def write(name,items):
    (out/(name+'.tex')).write_text(''.join(' & '.join(map(str,r))+r' \\'+'\n' for r in items))


def design():
    f=Fig('Five overlapping decisions and one shared read port','contexts',232)
    f.text(1,12,'ONE PIPELINE   /   FIVE INDEPENDENT REQUESTS',10,bold,TEAL)
    titles=['Read','Count','Coarse','Refine','Test']
    captions=['32 bits','add digit','width 4','width 1','all rivals']
    for j,(h,b) in enumerate(zip(titles,captions)):
        x=2+106*j
        f.box(x,26,92,h,b,j in (2,3))
        if j!=4:f.line([(x+93,48),(x+104,48)],TEAL,1.1,True)
    f.line([(472,71),(472,87),(47,87),(47,72)],TEAL,1.1,True)
    f.rect(117,78,282,17,WHITE,0)
    f.text(258,90,'If undecided, keep the gaps and read the next plane',9.4,bold,TEAL,'c',278)
    labels=get('results/radio.json')
    g=labels['groups']['noise100']['group']
    lengths=[]
    for row in (ROOT/'work/radio/cases.txt').open():
        cols=row.split()
        if int(cols[0])==g:lengths.append(int(cols[2+labels['columns'].index('pair')]))
        if len(lengths)>=16:break
    assert lengths[:5]==[2,2,2,3,3]
    f.text(2,115,'Tick',10,bold,GREY)
    for t in range(15):
        x=81+29*t
        f.text(x+13,115,t+1,9.4,bold,GREY,'c')
    f.line([(79,121),(514,121)],GRID,.8)
    f.text(2,143,'Query',10,bold,INK)
    f.text(2,169,'Plane',10,bold,INK)
    f.text(2,195,'Returned',10,bold,INK)
    slots=[None]*5;cursor=0;due={}
    for t in range(15):
        k=t%5
        if slots[k] is None:
            slots[k]=(cursor,1)
            cursor+=1
        i,p=slots[k]
        release=p==lengths[i]
        if release:
            due[t+4]=i
            slots[k]=None
        else:slots[k]=(i,p+1)
        x=81+29*t
        f.rect(x,127,26,22,TEAL if i>=5 else SEA,3)
        f.text(x+13,142,chr(65+i),11,bold,WHITE if i>=5 else INK,'c')
        f.rect(x,153,26,22,FILL,3)
        f.text(x+13,168,str(p),10.4,font,INK,'c')
        if t in due:
            f.rect(x,179,26,22,TAN,3)
            f.text(x+13,195,chr(65+due[t]),11,bold,RUST,'c')
        else:f.line([(x+10,190),(x+16,190)],GRID,.75)
    for t in (5,10):f.line([(79+29*t,124),(79+29*t,203)],GREY,.6)
    f.text(2,222,'Queries F, G and H reuse the slots freed by A, B and C. D and E need a third plane.',10,font,GREY)
    f.save()


def figures(r):
    f=Fig('Resident decision rates at three routed placements','throughput',245)
    f.text(0,12,'RESIDENT QUERY RATE',10.5,bold,TEAL)
    f.text(514,12,'Million decisions / s',10,font,GREY,'r')
    left=119;right=457
    X=lambda rate:left+(right-left)*rate/40
    for k in range(0,41,10):
        x=X(k)
        f.line([(x,36),(x,197)],GRID,.55)
        f.text(x,30,str(k),9.5,font,GREY,'c')
    for j,name in enumerate(names):
        y=49+j*27
        val=r[name]
        col=colors[name]
        f.text(0,y+3,labels[name],10.6,bold,INK,'l',110)
        mid=val['compute_Mquery_s']
        f.rect(left,y-6,X(mid)-left,12,col,2)
        a,b=(X(val[v+'_MHz']/val['read_mean']) for v in ('min','max'))
        f.line([(a,y),(b,y)],INK,1.25)
        for x in (a,b):f.line([(x,y-4),(x,y+4)],INK,1)
        f.text(515,y+3,f'{mid:.2f}',11,bold,col,'r')
    f.line([(0,202),(518,202)],GRID,.75)
    f.text(1,219,'Bars use the median frequency. Whiskers span the three placements.',10,font,GREY)
    f.text(1,235,'The last row includes the buffer for returning answers in order.',10,font,GREY)
    f.save()
    f=Fig('Input bandwidth and fresh 16-query batches','batchrates',229)
    f.text(0,12,'FRESH BATCHES   /   MILLION DECISIONS PER SECOND',10.3,bold,TEAL)
    X=lambda x:30+(x/160)*480
    Y=lambda y:183-y*25
    for y in range(0,7,2):
        f.line([(30,Y(y)),(511,Y(y))],GRID,.55)
        f.text(21,Y(y)+3,y,9.6,font,GREY,'r')
    for x in range(0,161,20):
        f.text(X(x),198,x,9.8,font,GREY,'c')
    f.text(272,220,'Input limit during loading  /  million 32-bit words per second',10.2,bold,GREY,'c')
    f.line([(X(30),32),(X(30),Y(0))],GREY,.85,False,True)
    for j,name in enumerate(('deep','wide','refined','ordered')):
        v=r[name]; a=61+110*j
        f.line([(a,25),(a+17,25)],colors[name],1.8,False,name=='ordered')
        f.text(a+21,28,labels[name],9.8,bold,colors[name])
        mhz,slots=v['median_MHz'],v['finite_slots']
        vals=[(X(x),Y(1/(12/min(mhz,x)+slots/mhz) if x else 0)) for x in range(161)]
        f.line(vals,colors[name],1.45,False,name=='ordered')
        f.rect(X(30)-1.9,Y(v['at_30_Mquery_s'])-1.9,3.8,3.8,colors[name],1.8)
    f.text(X(30)+5,Y(4.12),'RTL test',9.3,bold,GREY)
    f.text(X(30)+5,Y(3.62),'30 Mword/s',9.3,font,GREY)
    f.save()


def tables(r):
    def fmt(x,p=2):return f'{x:.{p}f}'
    def line(n,cols):
        return [labels[n]]+[fmt(r[n][k],p) for k,p in cols]
    write('parallel_hw',[line(n,[('lut',0),('ff',0),('carry',0),('lc',0),('min_MHz',2),('median_MHz',2),('max_MHz',2)]) for n in names])
    write('parallel_rates',[line(n,[('read_mean',3),('finite_slots',3),('compute_Mquery_s',2),('finite_Mquery_s',2),('loaded_Mquery_s',2),('at_30_Mquery_s',3)]) for n in names])
    write('parallel_latency',[line(n,[('mean_ns',1),('p95_ns',1),('worst_ns',1),('worst_saturated',2),('steady_window_returns',0),('measured_window_Mquery_s',2)]) for n in names])
    write('parallel_energy',[line(n,[('mapped_um2',0),('steady_sinks_per_volume',0),('steady_clock_per_volume',0),('pin_pJ_per_steady_volume',2),('loaded_sinks',0),('pin_pJ_per_loaded_query',2)]) for n in names])
    index={(row['group'],row['name']):row for row in csvdata('latency.csv')}
    data=[]
    for k,label in [('noise25','0.25'),('noise50','0.5'),('noise100','1'),('noise200','2'),('noise400','4')]:
        col=lambda n,key:float(index[k,n][key])
        data.append([label,fmt(col('interleaved','planes'),3),fmt(col('refined','planes'),3)]+[fmt(col(n,'compute_Mquery_s')) for n in ('deep','wide','interleaved','refined','ordered')])
    write('parallel_noise',data)


if __name__=='__main__':
    design()
    values={d['name']:{k:float(v) for k,v in d.items() if k!='name'} for d in csvdata('systems.csv')}
    tables(values);figures(values)

"""Typed LaTeX fragments. Numeric entries are derived from the benchmark CSV files."""
from pathlib import Path
import sys,csv
from figures import data,ROOT

rows,area=data()
out=ROOT/'paper/tables'
out.mkdir(exist_ok=True)
key='noise100'
names={'fixed':'Full','pipe':'Pipeline','sign':'Sign / original','rtgap':'Diameter',
       'rtmin':'Exact minimum','rtpair':'Full-width pair','boundpair':'Compact pair','interval':'Separate intervals',
       'fold':'Bucket / original','plain':'Without sign test','fast':'Bucket','lift':'Prefix guard',
       'rtsign':'Sign only','stream':'Direct stream','buffer':'Buffer + bucket','bufref':'Buffer + pipeline',
       'digits_fold':'Bucket','digits_fixed':'Full','digits_pair':'Pair bound',
       'q1':'1','q2':'2','q8':'8','q16':'16'}


def num(v,p=2):
    if v is None or v=='':
        return '--'
    return f'{float(v):.{p}f}'


def cell(d,k,p=2):
    return num(d.get(k),p)


def write(name,items):
    result=[]
    for parts in items:
        result.append(' & '.join(str(v) for v in parts)+r' \\')
    (out/(name+'.tex')).write_text('\n'.join(result)+'\n')


def hw(m):
    h=area[m]
    r=rows[m,key]
    return [names[m],h['lut4'],h['ff'],h['carry'],cell(h,'logic_cells',0),
            cell(h,'mhz_median'),cell(h,'area_um2',0),cell(r,'mean_planes'),cell(r,'est_Mquery_s')]

main=['fixed','pipe','rtsign','interval','rtgap','rtpair','boundpair','rtmin','fold','fast','lift']
write('hardware',[hw(m) for m in main])
write('activity',([names[m]]+[cell(rows[m,key],col,precision) for col,precision in [
    ('fpga_net_toggles',0),('fpga_sink_toggles',0),('fpga_clock_edges',0),
    ('stdcell_signal_pJ',2),('stdcell_clock_pJ',2),('stdcell_pin_pJ',2),('stdcell_pin_plus_5fF_pJ',2)]]
    for m in ['fixed','pipe','rtpair','boundpair','rtgap','rtmin','fold','fast','lift']))
write('clock',([names[m]]+[cell(area[m],k) for k in ['mhz_min','mhz_median','mhz_max']]+
     [cell(rows[m,key],k,1) for k in ['est_latency_ns']]+[cell(rows[m,key],'worst_Mquery_s')]
    for m in ['pipe','rtpair','boundpair','rtmin','fast','lift']))
write('buckets',([('4' if m=='fold' else names[m]),area[m]['lut4'],area[m]['ff'],
     cell(area[m],'mhz_median'),cell(rows[m,key],'mean_planes',3),cell(rows[m,key],'est_Mquery_s')]
     for m in ['q1','q2','fold','q8','q16']))
sets=[('noise25','0.25'),('noise50','0.50'),('noise100','1.00'),('noise200','2.00'),('noise400','4.00'),
      ('faded','Faded'),('uniform','Random'),('collision','Two signals'),('tie','Tie'),('lsb','LSB only')]
write('sensitivity',([title,rows['fast',g]['queries'],cell(rows['rtpair',g],'mean_planes',3),
     cell(rows['fast',g],'mean_planes',3),rows['fast',g]['p95_inclusive_latency'],
     num(float(rows['fast',g]['fraction_all'])*100,1),cell(rows['fast',g],'est_Mquery_s'),
     cell(rows['fast',g],'stdcell_pin_pJ')] for g,title in sets))
write('streaming',([names[m],area[m]['lut4'],area[m]['ff'],cell(area[m],'logic_cells',0),
    cell(area[m],'mhz_median'),cell(rows[m,key],'mean_slots'),cell(rows[m,key],'est_Mquery_s'),
    cell(rows[m,key],'stdcell_pin_pJ')] for m in ['stream','buffer','bufref']))
write('transfer',([names[m],area[m]['lut4'],area[m]['ff'],cell(area[m],'logic_cells',0),
   cell(area[m],'mhz_median'),cell(rows[m,'digits'],'mean_slots'),cell(rows[m,'digits'],'est_Mquery_s'),
   cell(rows[m,'digits'],'stdcell_pin_pJ')] for m in ['digits_fixed','digits_pair','digits_fold']))
write('widths',([area[m]['bits'],names[m.split('_')[-1]],area[m]['lut4'],area[m]['ff'],
    cell(area[m],'logic_cells',0),cell(area[m],'mhz_median'),cell(rows[m,key],'mean_slots'),cell(rows[m,key],'est_Mquery_s')]
    for m in ['b8_fixed','b8_fast','b16_fixed','b16_fast']))

def sources():
    path=ROOT/'results/resident.csv'
    label={'pipe':'Pipeline','rtpair':'Full-width pair','boundpair':'Compact pair',
           'rtmin':'Exact minimum','fast':'Bucket','demand_fast':'Demand bucket'}
    assert path.is_file(), 'First run bench/source_summary.py'
    for r in csv.DictReader(path.open()):
        yield [label[r['name']]]+[cell(r,k,p) for k,p in [
            ('lc',0),('mhz_median',2),('words',3),('slots',3),('est_Mquery_s',2),
            ('loaded_Mquery_s',2),('steady_sink_toggles',0),('loaded_sink_toggles',0)]]


write('source',sources())


def minimal():
    import json
    m=json.loads((ROOT/'results/minimal/mapping.json').read_text())['measurements']
    for key,title in [('fixed','Full'),('fold','Bucket'),('minimum','Exact state table')]:
        r=m[key]
        cells=r['cells']
        ff=sum(v for k,v in cells.items() if k.startswith('SB_DFF'))
        yield [title,cells['SB_LUT4'],ff,cells.get('SB_CARRY',0),r['lc'],r['ram'],num(r['mhz'])]
write('minimal',minimal())

"""Price a common write bandwidth and test the resulting write cadence in RTL."""
from pathlib import Path
from statistics import median
from fractions import Fraction
from math import ceil
from resident import paths,DESIGNS
from report import save,get
from common import init,run,ivl,sha,save_json


def cadence(n,clock,rate):
    # Start empty. At edge i emit the next available word, at most one per cycle.
    ratio=min(Fraction(str(rate))/Fraction(str(clock)),1)
    result=[]
    issued=0
    while issued<n:
        budget=(len(result)+1)*ratio
        take=issued+1<=budget
        result.append(take)
        issued+=int(take)
    assert len(result)==ceil(n/ratio)
    return result


def test(name,speed,rate):
    source,core=paths(name)
    build=Path('work/source')/name
    record=get('results/resident/'+name+'/test.json')
    pattern=build/'pat.hex'
    tb=build/'bank.sv'
    assert record['bus_checked'] and record['model']==sha('bench/source_test.py')
    assert record['stim']==sha(pattern) and record['tb']==sha(tb)
    assert record['source']==sha(source) and record['core']==sha(f'rtl/{core}.v')
    vec=[int(line,16) for line in pattern.read_text().splitlines()]
    assert len(vec)==record['cycles']
    out=Path('work/supplier')/name
    out.mkdir(exist_ok=True,parents=True)
    expanded=[]
    ctr=0
    pos=0
    slots=cadence(192,speed,rate)
    while pos<len(vec):
        v=vec[pos]
        # rst,wr are the two highest bits of each 90-bit monitor row.
        if v>>88==3:
            page=iter(vec[pos:pos+192])
            hold=1<<89
            for valid in slots:
                if valid:
                    item=next(page)
                    assert item>>88==3
                    expanded.append(item)
                    hold=item^(1<<88)
                else:
                    expanded.append(hold)
            assert next(page,None) is None
            pos+=192
            ctr+=1
        else:
            assert v>>88==0
            expanded.append(v)
            pos+=1
    assert ctr==13 and len(expanded)-len(vec)==ctr*(len(slots)-192)
    pat=out/'slower.hex'
    pat.write_text(''.join(f'{v:x}\n' for v in expanded))
    harness=out/'slower.sv'
    rtl=tb.read_text()
    assert rtl.count(str(len(vec)))==1
    harness.write_text(rtl.replace(str(pattern),str(pat)).replace(f'i<{len(vec)};',f'i<{len(expanded)};')
                      .replace(f'[0:{len(vec)-1}]',f'[0:{len(expanded)-1}]'))
    run(ivl()+['-s','tb','-o',out/'program',harness,source,f'rtl/{core}.v'],out/'compile.log')
    seconds=run(['vvp',out/'program'],out/'run.log',timeout=2400)
    assert 'VERIFIED 208' in (out/'run.log').read_text()
    print(name,len(slots),'write slots including',len(slots)-192,'idle, all 208 RTL responses match',flush=True)
    return dict(queries=208,batches=ctr,cycles=len(expanded),write_slots=len(slots),
                seconds=seconds,pattern=sha(pat),harness=sha(harness),original=sha(pattern),
                source=sha(source),core=record['core'],status='PASS')


if __name__=='__main__':
    init()
    experiments=[]; checks={}; times={}
    for name in ['fast','pipe','rtmin','demand_fast','boundpair','rtpair']:
        root=Path('results/resident')/name
        freq=median(get(root/f'route{s}.json')['mhz'] for s in (1,2,3))
        info=get(root/'mapped.json')
        cold=info['metrics']['cold']['slots']/(info['pages']*info['batches'])
        times[name]=freq,cold
        checks[name]=test(name,freq,30)
        for r in [10,20,25,30,35,40,45,50,60,75,100]:
            ideal=12/min(freq,r)+cold/freq
            cycles=len(cadence(192,freq,r))
            quantized=(cycles/16+cold)/freq
            assert quantized+1e-10>=ideal and quantized-ideal<=1/(16*freq)+1e-10
            experiments.append(dict(name=name,supplier_Mwords_s=r,clock_MHz=freq,batch_writes=192,
                batch_write_slots=cycles,cold_slots_per_query=cold,ideal_Mquery_s=1/ideal,
                integer_slots_Mquery_s=1/quantized))
    fb,cb=times['fast']; fp,cp=times['pipe']
    switch=12/((12+cb)/fb-cp/fp)
    assert fb<switch<fp
    assert cb/fb<cp/fp and (12+cb)/fb>(12+cp)/fp
    save('results/supply.csv',experiments)
    save_json('results/supply.json',dict(status='PASS',rate=30,model=sha(__file__),
        threshold_Mwords_s=switch,checks=checks))
    print('ideal crossing',switch,'Mwords/s')
    for x in experiments:
        if x['supplier_Mwords_s']==30: print(x)

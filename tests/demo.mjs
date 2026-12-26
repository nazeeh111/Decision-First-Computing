// Exercise the shipped HTML logic offline, without hosting a server or a browser.
import { readFileSync, writeFileSync } from 'node:fs';
import { strict as assert } from 'node:assert';
import { createHash } from 'node:crypto';
import { runInNewContext } from 'node:vm';
import { fileURLToPath } from 'node:url';
process.chdir(fileURLToPath(new URL('..',import.meta.url)));
const html=readFileSync("demo/index.html","utf8");
const source=html.split("<script>")[1].split("</script>")[0];
const fields={};
for(const id of html.matchAll(/ id="([^"]+)"/g)){
  assert(!fields[id[1]]);
  fields[id[1]]={value:"",textContent:"",setAttribute(k,v){this[k]=v}};
}
fields.mode.value="fast"; fields.case.value="noise100";
const model=runInNewContext(source+"\n;({solve,completion,examples,codes});",{
  document:{getElementById(id){assert(fields[id],id);return fields[id];}}
});
const book=JSON.parse(readFileSync("results/radio.json","utf8"));
const raw=readFileSync("work/radio/cases.txt","utf8");
const spec=JSON.parse(readFileSync("specs/radio.json","utf8"));
assert.equal(JSON.stringify(model.codes.map(row=>row.join(''))),JSON.stringify(spec.rows));
assert.equal(createHash("sha256").update(raw).digest("hex"),book.cases_sha256);
const counts={}; let cases=0,completions=0,controls=0;
const modes={fast:"fold",rtmin:"q1",lift:null,boundpair:"pair"};
for(const row of raw.trim().split("\n")){
  const fields=row.split(" ");
  const bits=fields.slice(-12).map(v=>parseInt(v,16));
  const x=Array.from({length:32},(_,i)=>bits.reduce((r,v,j)=>r*2+((v>>>i)&1)*(j===0?-1:1),0));
  cases++;
  for(const [name,col] of Object.entries(modes)){
    const result=model.solve(x,name);
    assert.equal(result.answer,Number(fields[1]));
    assert.equal(result.trace.at(-1).chosen,result.answer);
    if(col)assert.equal(result.trace.length,Number(fields[2+book.columns.indexOf(col)]));
    counts[name]=(counts[name]||0)+result.trace.length;
    if(cases%137!==1)continue;
    for(const state of result.trace){
      const mask=state.scale-1;
      for(const [j,row] of model.codes.entries()){
        const yy=x.map((v,k)=>((2047-v)&~mask)|(row[k]?0:mask));
        const costs=model.codes.map(m=>m.reduce((a,v,k)=>a+v*yy[k],0));
        assert.equal(state.possible.includes(j),costs.indexOf(Math.min(...costs))===j);
      }
    }
    for(const state of result.trace){
      if(state.t===12)continue;
      const changed=model.completion(x,state);
      for(let j=0;j<32;j++)assert.equal(x[j]>>(12-state.t),changed[j]>>(12-state.t));
      assert.equal(model.solve(changed,name).answer===result.answer,state.slack>=0);
      completions++;
    }
  }
}
for(const example of Object.keys(model.examples)){
  fields.case.value=example;fields.case.onchange();
  for(const mode of Object.keys(modes)){
    fields.mode.value=mode;fields.mode.onchange();
    const r=model.solve(model.examples[example],mode);
    assert.equal(fields.state.textContent,"Symbol "+String(r.answer).padStart(2,'0'));
    assert.equal(Number(fields.used.textContent),r.trace.length*32);
    if(example==='offset')assert.equal(r.trace.length,['lift','boundpair'].includes(mode)?2:12);
    fields.cursor.value='1';fields.cursor.oninput();
    while(!fields.next.disabled){fields.next.onclick();controls++;}
    assert.equal(fields.grid.innerHTML.match(/<td /g).length,192);
    if(!fields.test.disabled){fields.test.onclick();assert(fields.notice.textContent.includes('still selects'));controls++;}
    fields.reset.onclick();
    if(!fields.prev.disabled){fields.prev.onclick();fields.end.onclick();controls+=2;}
  }
}
fields.values.value="99999";fields.apply.onclick();
assert(fields.message.textContent.includes('32 whole'));
fields.values.value=Array(32).fill(-2048).join(' ');fields.apply.onclick();
assert.equal(fields.state.textContent,'Symbol 00');
const report={status:"PASS",cases,counts,completions,controls,
  sha256:createHash("sha256").update(html).digest("hex"),method:"Node model and mock controls; no layout or browser assertion"};
writeFileSync('results/demo.json',JSON.stringify(report,null,2)+'\n');
console.log(report);

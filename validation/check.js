const assert=require('node:assert/strict'),{parse,verify,bom,solve}=require('../app/model')
const server=require('../app/server')(0,':memory:')
server.on('listening',async()=>{try{
const raw='PO-001 M12 PO 1450 t 1.2',e=parse(raw)
assert.equal(e.carbon,1740)
for(const x of ['','無法識別','PO-1 M12 PO 0 t 1','PO-1 M12 PO 1 kWh 1','PO-1 M12 WO 3 kWh -1','PO-1 XYZ PO 1 t 1',raw+' 5'])assert.throws(()=>parse(x))
verify(Array.from({length:1000},(_,i)=>parse('T-'+i+' M12 WO 10 kWh 0.474')))
assert.throws(()=>verify([e,e]))
for(const key of ['carbon','debit','credit','sku','factor'])assert.throws(()=>verify([{...e,[key]:0}]))
assert.equal(bom([e],2975)[0].pcf.toFixed(2),'1.76')
assert.equal(bom([e,parse('WO-01 M12 WO 800000 kWh 0.474')],2975)[0].layers[1],379.2/1450)
for(const price of [0,1000,2975,6000]){
 const p=solve(price,40)
 assert.equal(p.count,2592)
 assert.equal(p.best.score,Math.min(...p.feasible.map(r=>r.score)))
 const front=p.feasible.filter(r=>!p.feasible.some(y=>y.cost<=r.cost&&y.emissions<=r.emissions&&(y.cost<r.cost||y.emissions<r.emissions)))
 assert.deepEqual(front,p.front)
 assert.equal(p.feasible.find(r=>r.s===65&&r.a===65&&r.g===40).cost,3025905)
}
const base='http://127.0.0.1:'+server.address().port
async function post(body){return fetch(base+'/approve',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)})}
const payload={raw,id:e.id,confirm:true,reviewer:'QA',carbon:0}
assert.equal((await post({...payload,confirm:false})).status,400)
assert.equal((await (await post(payload)).json()).carbon,1740)
assert.equal((await post(payload)).status,400)
assert.equal((await (await fetch(base+'/export')).json()).plan.feasible.length,2592)
const batch=async csv=>fetch(base+'/batch',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({csv,confirm:true,reviewer:'QA'})})
const csv=require('fs').readFileSync(__dirname+'/example.csv','utf8')
assert.equal((await batch(csv.replace('PO-001','PO-002').replace('WO-001','PO-001'))).status,400)
assert.equal((await batch(csv.replace('PO-001','PO-002'))).status,200)
assert.equal((await (await fetch(base+'/state')).json()).entries.length,3)
console.log('PASS | parsing, journal integrity, BOM, enumeration, Pareto, approval, export')
}finally{server.close()}})

// Synthetic annual lots. Mass in tonnes, power in kWh, money in TWD.
const products=[
 {id:'M12',name:'M12 螺栓',tons:1450,price:98000,cost:74500,layers:[1.58,.29,.18,.09]},
 {id:'AL6061',name:'鋁法蘭',tons:620,price:215000,cost:159100,layers:[4.82,.77,.38,.15]},
 {id:'S45C',name:'鋼螺帽',tons:534,price:76000,cost:59280,layers:[1.44,.25,.15,.08]}
]
function check(ok,msg){if(!ok)throw Error(msg)}
function parse(raw){
 check(typeof raw==='string'&&raw.length<500,'請輸入單筆文字')
 const m=/^([A-Za-z0-9-]{2,32}) +(M12|AL6061|S45C) +(PO|WO|FO|SO) +([0-9]+(?:\.\d{1,3})?) +(t|kWh|L) +([0-9]+(?:\.\d{1,5})?)$/.exec(raw.trim())
 check(m,'格式不符或資料不完整，停止過帳')
 const [,id,sku,type,q,unit,f]=m, qty=Number(q),factor=Number(f), mass=['PO','SO'].includes(type)
 check(unit===(mass?'t':type==='FO'?'L':'kWh')&&qty>0&&qty<=(mass?10000:1e7)&&factor>0&&factor<=(type==='WO'?2:20),'單位不符或超出示範範圍')
 const carbon=qty*factor/(mass?1:1000)
 return {id:id.toUpperCase(),sku,type,qty,unit,factor,carbon,raw,
 debit:{PO:'原料碳資產',SO:'銷貨碳成本',FO:'在製碳資產',WO:'在製碳資產'}[type],credit:{PO:'供應鏈碳來源',SO:'成品碳資產',FO:'燃料碳來源',WO:'電力碳來源'}[type]}
}
function verify(entries){
 const ids=new Set()
 for(const e of entries){
 const expected=parse(e.raw)
 check(!ids.has(expected.id),'重複單號')
 ids.add(expected.id)
 for(const key of Object.keys(expected))check(expected[key]===e[key],'原始單據與分錄不一致')
 }
}
function bom(entries,carbonPrice){
 verify(entries)
 return products.map(p=>{
 const layers=p.layers.slice()
 for(const [i,type] of ['PO','WO','FO'].entries()){
 const rows=entries.filter(e=>e.sku===p.id&&e.type===type)
 // Imported batches replace the synthetic annual layer, never append to it.
 if(rows.length)layers[i]=rows.reduce((a,e)=>a+e.carbon,0)/p.tons
 }
 const pcf=layers.reduce((a,b)=>a+b,0)
 return {...p,layers,pcf,margin:100*(p.price-p.cost-pcf*carbonPrice)/p.price}
 })
}
// Independent annual procurement basket. No conversion to statutory CBAM liability.
function solve(price,cap){
 check(Number.isFinite(price)&&price>=0&&price<=10000&&Number.isInteger(cap)&&cap>=0&&cap<=60,'參數超界')
 const feasible=[]
 for(let s=15;s<=90;s+=5)for(let a=10;a<=95;a+=5)for(let g=0;g<=cap;g+=5){
 const cost=Math.round((2148*900*(s-15)+713*2700*(a-10)+2175000*1.15*g)/100)
 const emissions=+(2148*(1.98-1.26*s/100)+713*(4.55-3.10*a/100)+2175000*.474*(1-g/100)/1000).toFixed(6)
 feasible.push({s,a,g,cost,emissions,score:cost+emissions*price})
 }
 feasible.sort((x,y)=>x.cost-y.cost||x.emissions-y.emissions)
 const front=[]
 for(const row of feasible)if(!front.length||row.emissions<front.at(-1).emissions)front.push(row)
 const best=front.reduce((x,y)=>y.score<x.score?y:x)
 return {price,cap,count:feasible.length,base:front[0],best,front,feasible}
}
module.exports={products,parse,verify,bom,solve,check}

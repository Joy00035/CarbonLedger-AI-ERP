const {solve,bom,parse}=require('../app/model')
const fs=require('node:fs')
const summary=[0,500,1000,2000,2975].map(price=>{
 const p=solve(price,40)
 return {price,count:p.count,front:p.front.length,best:p.best}
})
const p=solve(2975,40)
const rows=p.feasible.map(r=>[r.s,r.a,r.g,r.cost,r.emissions,r.score.toFixed(3),Number(p.front.includes(r))].join(','))
fs.writeFileSync(__dirname+'/candidates.csv',['steel_pct,al_pct,power_pct,premium_twd,emissions_t,score_twd,non_dominated',...rows].join('\n')+'\n')
const finance=[[186,0],[451,0],[451,3025905],[451,p.best.cost]].map(([benefit,extra])=>{
 const annual=benefit*10000-480000-extra
 return {benefit:benefit*10000,extra,annual,months:annual>0?2400000*12/annual:null}
})
const m12=[[],[parse('PO-001 M12 PO 1450 t 1.2')]].map(entries=>bom(entries,2975)[0])
fs.writeFileSync(__dirname+'/results.json',JSON.stringify({summary,finance,m12},null,2)+'\n')

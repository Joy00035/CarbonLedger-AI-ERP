const {parse,check}=require('./model')
function batch(csv){
 const [header,...lines]=csv.trim().split(/\r?\n/)
 check(header==='id,sku,type,qty,unit,factor'&&lines.length>0&&lines.length<=50,'CSV 欄位或筆數錯誤')
 const rows=lines.map(l=>{
 const cells=l.split(',')
 check(cells.length===6&&cells.every(v=>/^[-.A-Za-z0-9]+$/.test(v)),'欄位不可空白或含特殊符號')
 return {...parse(cells.join(' ')),source:l}
 })
 check(new Set(rows.map(r=>r.id)).size===rows.length,'批次內單號重複')
 return rows
}
module.exports=batch

const $=id=>document.getElementById(id),fmt=x=>x.toLocaleString('en-US',{maximumFractionDigits:3})
$('shared').hidden=!location.pathname.startsWith('/lab/')
const escapeCell=x=>String(x).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;')
const table=(heads,rows)=>'<table><tr>'+heads.split(' ').map(x=>'<th>'+x+'</th>').join('')+'</tr>'+rows.map(r=>'<tr>'+r.map(x=>'<td>'+escapeCell(x)+'</td>').join('')+'</tr>').join('')+'</table>'
async function api(path,body){
 const r=await fetch(path.slice(1),body&&{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)})
 const d=await r.json();if(!r.ok)throw Error(d.error);return d
}
function act(fn){return async()=>{ $('msg').textContent='';try{await fn()}catch(e){$('msg').textContent=e.message}}}
function tab(b){$('ledger').hidden=b;$('sourcing').hidden=!b;$('book').classList.toggle('active',!b);$('buy').classList.toggle('active',b)}
$('book').onclick=()=>tab(false);$('buy').onclick=()=>tab(true);tab(false)
let current,seq=0
function clearEntry(){current=null;$('approve').disabled=true;$('detail').textContent=''}
$('raw').oninput=clearEntry
$('preview').onclick=act(async()=>{
 clearEntry();const e=await api('/preview',{raw:$('raw').value})
 if(e.raw!==$('raw').value)return
 current=e;$('detail').textContent=e.id+'　借 '+e.debit+'　貸 '+e.credit+'　各 '+e.carbon+' tCO₂e';$('approve').disabled=false
})
$('approve').onclick=act(async()=>{
 await api('/approve',{raw:$('raw').value,id:current.id,confirm:true,reviewer:$('reviewer').value})
 clearEntry();await load();$('msg').textContent='已過帳，產品毛利已更新'
})
async function load(){
 const q='?price='+$('price').value+'&cap='+$('cap').value,n=++seq
 const data=await api('/state'+q),{entries,bom,plan:p}=data
 if(n!==seq)return;renderExtra(data)
 $('pct').textContent=p.cap+'%';$('download').href='export'+q
 $('products').innerHTML=table('產品 年產量(t) 原料 電力 加工 其他 足跡合計 調整後毛利率',bom.map(x=>[x.id+' '+x.name,fmt(x.tons),...x.layers.map(fmt),fmt(x.pcf),fmt(x.margin)+'%']))
 $('journal').innerHTML=entries.length?table('單號 產品 借方 貸方 tCO₂e 覆核人 時間(UTC)',entries.slice().reverse().map(x=>[x.id,x.sku,x.debit,x.credit,fmt(x.carbon),x.reviewer,x.time])):'尚無過帳紀錄，產品表使用基準資料。'
 const b=p.best,f=p.front,z=f.at(-1),a=p.base
 $('cards').innerHTML=[['可行方案',fmt(p.count)+' 組'],['非支配方案',f.length+' 組'],['新增支出',fmt(b.cost/10000)+' 萬元'],['較基準減排',fmt(a.emissions-b.emissions)+' t']].map(([k,v])=>'<article>'+k+'<b>'+v+'</b></article>').join('')
 const X=r=>90+840*r.cost/z.cost,Y=r=>25+190*(a.emissions-r.emissions)/(a.emissions-z.emissions)
 $('plot').innerHTML='<svg viewBox="0 0 1010 255"><path d="M90 25V215H930" fill="none" stroke="#ccdadd"/><polyline stroke="#008575" fill="none" stroke-width="3" points="'+f.map(r=>X(r)+','+Y(r)).join(' ')+'"/><circle r="8" fill="#e87935" cx="'+X(b)+'" cy="'+Y(b)+'"/><text x="0" y="30">'+fmt(a.emissions)+'</text><text x="0" y="215">'+fmt(z.emissions)+'</text><text x="90" y="242">0</text><text x="910" y="242">'+fmt(z.cost/10000)+'</text></svg>'
 $('result').innerHTML=table('方案 再生鋼 再生鋁 綠電 排放(t) 增支＋影子碳成本(元)',[a,b].map((r,i)=>[i?'● 最低評估成本':'基準',r.s+'%',r.a+'%',r.g+'%',fmt(r.emissions),fmt(r.score)]))
}
$('price').onchange=$('cap').onchange=act(load);window.addEventListener('DOMContentLoaded',act(load))
$('batch').onclick=act(async()=>{
 const file=$('file').files[0]
 if(!file||file.size>3600)throw Error('請選擇小於 3,600 bytes 的 CSV')
 const csv=await file.text(),reviewer=$('reviewer').value
 const rows=await api('/batch',{csv})
 if(!confirm(rows.map(r=>r.raw+' → '+r.carbon+' tCO₂e').join('\n')+'\n確認為完整年度資料並過帳？'))return
 await api('/batch',{csv,reviewer,confirm:true})
 await load();$('msg').textContent='整批完成 '+rows.length+' 筆'
})
window.addEventListener('pageshow',event=>{if(event.persisted)act(load)()})

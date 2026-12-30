const pages={home:'overview',book:'ledger',ai:'lab',buy:'sourcing',tax:'fees'}
for(const key in pages)$(key).onclick=()=>{for(const k in pages){$(pages[k]).hidden=k!==key;$(k).classList.toggle('active',k===key)}}
let last,aiCase
function renderExtra(data){
 last=data
 const {entries,bom,months}=data
 const money=entries.map(x=>{
 const unit={PO:x.sku==='AL6061'?81500:34200,WO:3.9,FO:28.5,SO:bom.find(p=>p.id===x.sku).price}[x.type]
 const accounts={PO:['原料存貨','應付帳款'],WO:['製造費用','應付電費'],FO:['燃料費','應付帳款'],SO:['應收帳款','銷貨收入']}[x.type]
 return [x.id,...(x.financialEntry?[x.financialEntry.debitAcc,x.financialEntry.creditAcc]:accounts),fmt(unit),fmt(x.financialEntry?.amountNTD??x.qty*unit)]
 })
 $('money').innerHTML=table('單號 借方 貸方 估計單價(元) 借貸各(元)',money)
 $('sale').onclick=()=>{
 const row=bom.find(p=>p.id===$('saleproduct').value)
 clearEntry()
 $('raw').value=[$('saleid').value,row.id,'SO',$('saleqty').value,'t',row.pcf.toFixed(5)].join(' ')
 $('preview').click()
 }
 const total=bom.reduce((a,x)=>a+x.tons*x.pcf,0)
 const so=entries.filter(x=>x.type==='SO')
 const cards=[['產品年度排放',fmt(total)+' t'],['出貨碳移轉',fmt(so.reduce((a,x)=>a+x.carbon,0))+' t'],['已覆核分錄',entries.length+' 筆'],['低於 15% 毛利',bom.filter(x=>x.margin<15).length+' 項']]
 $('kpis').innerHTML=cards.map(([k,v])=>'<article>'+k+'<b>'+v+'</b></article>').join('')
 $('months').innerHTML=months.map(m=>'<div title="範疇一至三 '+[m.scope1,m.scope2,m.scope3].join(' / ')+'　目標 '+m.target+'">'+m.total+'<div style="height:'+m.total/15+'px;background:'+(m.total>m.target?'#c87537':'#008474')+'"></div>'+m.month+'</div>').join('')
 $('sales').innerHTML=table('產品 原預設 模型基準 目前足跡 低碳示例 出貨噸數 毛利率',bom.map((x,i)=>[x.name,[2.86,8.4,2.45][i],[2.14,6.12,1.92][i],fmt(x.pcf),[1.58,3.85,1.48][i],fmt(so.filter(y=>y.sku===x.id).reduce((a,y)=>a+y.qty,0)),fmt(x.margin)+'%']))
 const sums=new Map()
 for(const x of entries)for(const [i,key] of [x.debit,x.credit].entries()){if(!sums.has(key))sums.set(key,[0,0]);sums.get(key)[i]+=x.carbon}
 const v=fmt(entries.reduce((a,x)=>a+x.carbon,0))
 $('accounts').innerHTML=table('碳科目 借方 貸方',[...Array.from(sums,([k,r])=>[k,...r.map(fmt)]),['合計',v,v]])
 for(const x of entries.filter(x=>x.evidence)){
 const el=document.createElement('details'),summary=document.createElement('summary'),pre=document.createElement('pre')
 summary.textContent=x.id+' · '+x.evidence.citation;pre.textContent=JSON.stringify(x.evidence,null,2);el.append(summary,pre);$('accounts').append(el)
 }
 fees()
}
function fees(){
 const [t,l,e,f]=['tons','leak','eur','fx'].map(k=>Math.max(0,Number($(k).value)))
 const q=t<25000?0:l?t*l:t-25000
 $('tiers').innerHTML=table('方案 計費噸數 費率 年費(元)',[300,100,50].map((r,i)=>[['一般','優惠 B','優惠 A'][i],fmt(q),r,fmt(q*r)]))
 const rows=last.bom.map(x=>[x.id,x.tons,+x.pcf.toFixed(6),Math.round(x.tons*x.pcf*e*f)])
 $('exposure').innerHTML=table('產品 年量(t) 每噸足跡 情境成本(元)',rows)
 $('csv').onclick=()=>{const a=document.createElement('a');a.href='data:text/csv;charset=utf-8,'+encodeURIComponent('sku,tons,pcf,scenario_twd,eur,fx\n'+rows.map(r=>[...r,e,f].join(',')).join('\n'));a.download='scenario.csv';a.click()}
}
for(const k of ['tons','leak','eur','fx'])$(k).oninput=fees
$('single').onclick=()=>{$('tons').value=6100;fees()}
$('group').onclick=()=>{$('tons').value=32000;fees()}
$('milp').onclick=act(async()=>{
 const query={price:+$('price').value,cap:+$('cap').value,budget:+$('budget').value}
 $('solution').textContent='HiGHS 求解中…'
 try{
 const r=await api('/milp',query)
 if(query.price!==+$('price').value||query.cap!==+$('cap').value||query.budget!==+$('budget').value)return
 $('solution').textContent='預算 '+fmt(r.budget)+' 元 · 碳價 '+query.price+' · 綠電上限 '+query.cap+'%\n再生鋼 '+r.s+'%　再生鋁 '+r.a+'%　綠電 '+r.g+'%　增支 '+fmt(r.cost)+' 元　排放 '+fmt(r.emissions)+' t\n'+r.status+'　Gap '+r.gap+'　已通過窮舉驗算'
 }catch(e){$('solution').textContent='';throw e}
})
for(const k of ['price','cap','budget'])$(k).addEventListener('input',()=>{$('solution').textContent=''})
let revision=0
function resetAI(){revision++;aiCase=null;$('sign').hidden=true;$('trace').textContent='等待送入憑證。'}
$('sample').onchange=()=>{resetAI();$('upload').value='';$('scan').src='TX-'+$('sample').value+'.png'}
$('upload').onchange=()=>{resetAI();const file=$('upload').files[0];if(file)$('scan').src=URL.createObjectURL(file);else $('sample').onchange()}
$('typed').oninput=resetAI
async function analyze(image){
 resetAI();const id=revision
 $('trace').textContent='正在本機辨識與檢索…'
 try{
 let req={text:$('typed').value}
 if(image){
 const blob=await (await fetch($('scan').src)).blob()
 if(blob.size>3000000)throw Error('圖片過大')
 req={image:await new Promise((ok,bad)=>{const r=new FileReader();r.onload=()=>ok(r.result.split(',')[1]);r.onerror=bad;r.readAsDataURL(blob)})}
 }
 const r=await api('/agents',req)
 if(id!==revision)return
 $('trace').textContent=(r.text||'')+'\n'+(r.confidence==null?'文字輸入':'OCR 最低行分數 '+r.confidence)+'\n\n'+r.trace.map(x=>x.join('　')).join('\n')+'\n'+(r.hits||[]).map(h=>h.id+' 相似度 '+h.similarity).join('　')+'\n\n'+(r.note&&!r.blocked?'覆核提示 · '+r.note+'\n':'')+(r.blocked?'已攔截':r.draft.debit+' ／ '+r.draft.credit+'　'+String(r.draft.carbon)+' tCO₂e')
 if(!r.blocked){aiCase=r;$('sign').hidden=false}
 }catch(e){resetAI();throw e}
}
$('read').onclick=act(()=>analyze(true));$('readText').onclick=act(()=>analyze(false))
$('postAI').onclick=act(async()=>{
 const {raw,token,draft}=aiCase
 await api('/approve',{raw,token,id:draft.id,confirm:true,reviewer:$('who').value})
 resetAI();await load();$('book').click();$('msg').textContent='已保存分錄與檢索依據'
})

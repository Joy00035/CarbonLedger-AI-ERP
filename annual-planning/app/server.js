const {DatabaseSync}=require('node:sqlite')
const {parse,bom,solve,check}=require('./model')
const http=require('node:http'),fs=require('node:fs'),path=require('node:path')
function start(port=3721,file=path.join(__dirname,'ledger.db')){
 const db=new DatabaseSync(file)
 db.exec('CREATE TABLE IF NOT EXISTS journal(id TEXT PRIMARY KEY,record TEXT NOT NULL)')
 const rows=()=>db.prepare('SELECT record FROM journal ORDER BY rowid').all().map(r=>JSON.parse(r.record))
 const commit=records=>{
   db.exec('BEGIN')
   try{
     const insert=db.prepare('INSERT OR IGNORE INTO journal VALUES(?,?)')
     for(const record of records)check(insert.run(record.id,JSON.stringify(record)).changes===1,'單號重複，取消過帳')
     db.exec('COMMIT')
   }catch(error){db.exec('ROLLBACK');throw error}
 }
 const server=http.createServer(handler(rows,commit))
 server.on('close',()=>db.close())
 return server.listen(port,'127.0.0.1')
}

function handler(rows,commit){
 const pending=new Map()
 return async(req,res)=>{
 res.setHeader('Content-Security-Policy',"frame-ancestors 'none'; object-src 'none'; base-uri 'none'")
 const send=(data,type='application/json',status=200)=>{
 res.writeHead(status,{'Content-Type':type+'; charset=utf-8','Cache-Control':'no-store','X-Content-Type-Options':'nosniff'})
 res.end(type==='application/json'?JSON.stringify(data):data)}
 try{
 const url=new URL(req.url,'http://localhost'),route=url.pathname
 check(['127.0.0.1','localhost'].includes(req.headers.host.split(':')[0]),'請使用本機網址')
 if(req.method==='POST'){
 check(!req.headers.origin||req.headers.origin==='http://'+req.headers.host,'拒絕外部請求')
 check(req.headers['content-type']==='application/json','僅接受 JSON')
 let raw=''
 req.setEncoding('utf8')
 for await(const chunk of req){raw+=chunk;check(raw.length<(route==='/agents'?4200000:4096),'資料過長')}
 const body=JSON.parse(raw)
 if(route==='/agents'){
 const ai=await require('./bridge')({task:'agents',image:body.image,text:body.text})
 if(ai.blocked)return send(ai)
 const draft=parse(ai.raw),token=require('node:crypto').randomUUID()
 if(pending.size>=30)pending.delete(pending.keys().next().value)
 pending.set(token,ai)
 return send({...ai,draft,token})
 }
 if(route==='/milp'){
 const {price,cap,budget}=body
 check(Number.isInteger(budget)&&budget>=0&&budget<=100000000,'預算超界')
 const plan=solve(price,cap)
 const result=await require('./bridge')({task:'milp',price,cap,budget})
 const match=plan.feasible.find(x=>x.s===result.s&&x.a===result.a&&x.g===result.g)
 const min=Math.min(...plan.feasible.filter(x=>x.cost<=budget).map(x=>x.score))
 check(match&&match.cost<=budget&&match.cost===result.cost&&Math.abs(match.emissions-result.emissions)<1e-5&&Math.abs(min-result.score)<.001,'MILP 與獨立驗算不一致')
 return send({...result,verified:true})
 }
 if(route==='/batch'){
 const records=require('./batch')(body.csv)
 if(!body.confirm)return send(records)
 check(body.confirm===true&&/^[a-zA-Z0-9一-龥_-]{1,24}$/.test(body.reviewer||''),'請填覆核人代號')
 commit(records.map(row=>({...row,reviewer:String(body.reviewer),time:new Date().toISOString()})))
 return send({count:records.length})
 }
 const e=parse(body.raw)
 if(route==='/preview')return send(e)
 check(route==='/approve'&&body.confirm===true&&body.id===e.id,'請重新覆核')
 const reviewer=String(body.reviewer||'').trim()
 check(/^[a-zA-Z0-9一-龥_-]{1,24}$/.test(reviewer),'請填覆核人代號')
 const evidence=pending.get(body.token)
 if(body.token)check(evidence&&evidence.raw===body.raw,'請重新分析此憑證')
 const record={...e,reviewer,time:new Date().toISOString(),evidence}
 commit([record])
 pending.delete(body.token)
 return send(record)
 }
 check(req.method==='GET','不支援')
 if(['/state','/export'].includes(route)){
 const entries=rows(),plan=solve(Number(url.searchParams.get('price')??2975),Number(url.searchParams.get('cap')??40))
 const data={months:require('./months.json'),notice:'模擬情境，非申報檔',entries,bom:bom(entries,plan.price),plan}
 if(route==='/export')res.setHeader('Content-Disposition','attachment; filename=scenario.json')
 else delete plan.feasible
 return send(data)
 }
 if(/^\/TX-(123|234|345|456|567)\.png$/.test(route))return send(fs.readFileSync(path.join(__dirname,'../assets',route)),'image/png')
 const type={'/extra.js':'text/javascript','/':'text/html','/ui.js':'text/javascript','/style.css':'text/css'}[route]
 if(!type)return send({error:'無此頁面'},'application/json',404)
 send(fs.readFileSync(path.join(__dirname,'public',route==='/'?'index.html':route)),type)
 }catch(e){send({error:e.message},'application/json',e.status||400)}
 }
}
if(require.main===module)start()
module.exports=start
module.exports.handler=handler

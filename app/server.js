const {DatabaseSync}=require('node:sqlite')
const {parse,bom,solve,check}=require('./model')
const http=require('node:http'),fs=require('node:fs'),path=require('node:path')
function start(port=3721,file=path.join(__dirname,'ledger.db')){
 const db=new DatabaseSync(file)
 db.exec('CREATE TABLE IF NOT EXISTS journal(id TEXT PRIMARY KEY,record TEXT NOT NULL)')
 const rows=()=>db.prepare('SELECT record FROM journal ORDER BY rowid').all().map(r=>JSON.parse(r.record))
 const server=http.createServer(async(req,res)=>{
 const send=(data,type='application/json',status=200)=>{
 res.writeHead(status,{'Content-Type':type+'; charset=utf-8','Cache-Control':'no-store','X-Content-Type-Options':'nosniff'})
 res.end(type==='application/json'?JSON.stringify(data):data)}
 try{
 const url=new URL(req.url,'http://localhost'),route=url.pathname
 if(req.method==='POST'){
 check(req.headers['content-type']==='application/json','僅接受 JSON')
 let raw=''
 req.setEncoding('utf8')
 for await(const chunk of req){raw+=chunk;check(raw.length<4096,'資料過長')}
 const body=JSON.parse(raw)
 if(route==='/batch'){
 const records=require('./batch')(body.csv)
 if(!body.confirm)return send(records)
 check(body.confirm===true&&/^[a-zA-Z0-9一-龥_-]{1,24}$/.test(body.reviewer||''),'請填覆核人代號')
 db.exec('BEGIN')
 try{
 for(const row of records){
 const entry={...row,reviewer:body.reviewer,time:new Date().toISOString()}
 check(db.prepare('INSERT OR IGNORE INTO journal VALUES(?,?)').run(row.id,JSON.stringify(entry)).changes===1,'單號重複，整批取消')
 }
 db.exec('COMMIT')
 }catch(error){db.exec('ROLLBACK');throw error}
 return send({count:records.length})
 }
 const e=parse(body.raw)
 if(route==='/preview')return send(e)
 check(route==='/approve'&&body.confirm===true&&body.id===e.id,'請重新覆核')
 const reviewer=String(body.reviewer||'').trim()
 check(/^[a-zA-Z0-9一-龥_-]{1,24}$/.test(reviewer),'請填覆核人代號')
 const record={...e,reviewer,time:new Date().toISOString()}
 check(db.prepare('INSERT OR IGNORE INTO journal VALUES(?,?)').run(e.id,JSON.stringify(record)).changes===1,'重複單號，已拒絕')
 return send(record)
 }
 check(req.method==='GET','不支援')
 if(['/state','/export'].includes(route)){
 const entries=rows(),plan=solve(Number(url.searchParams.get('price')??2975),Number(url.searchParams.get('cap')??40))
 const data={notice:'模擬情境，非申報檔',entries,bom:bom(entries,plan.price),plan}
 if(route==='/export')res.setHeader('Content-Disposition','attachment; filename=scenario.json')
 else delete plan.feasible
 return send(data)
 }
 const type={'/':'text/html','/ui.js':'text/javascript','/style.css':'text/css'}[route]
 if(!type)return send({error:'無此頁面'},'application/json',404)
 send(fs.readFileSync(path.join(__dirname,'public',route==='/'?'index.html':route)),type)
 }catch(e){send({error:e.message},'application/json',400)}
 })
 server.on('close',()=>db.close())
 return server.listen(port,'127.0.0.1')
}
if(require.main===module)start()
module.exports=start

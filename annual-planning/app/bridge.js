const {spawn}=require('node:child_process'),path=require('node:path')
let busy=false
module.exports=async function run(payload){
 if(busy)throw Error('本機運算中，請稍後重試')
 busy=true
 try{return await new Promise((resolve,reject)=>{
 const child=spawn(path.resolve(__dirname,'../.venv/Scripts/python.exe'),['-X','utf8',path.join(__dirname,'worker.py')],{windowsHide:true,timeout:90000})
 let out='',err=''
 child.stdout.on('data',b=>out+=b)
 child.stderr.on('data',b=>err+=b)
 child.once('error',()=>reject(Error('請先在專案根目錄執行 annual-planning/setup.ps1')))
 child.stdin.on('error',reject)
 child.on('close',code=>{
 try{if(code!==0)throw Error()
 resolve(JSON.parse(out))}catch{console.error(err.slice(-600));reject(Error('運算失敗，請檢查檔案、套件與模型'))}
 })
 child.stdin.end(JSON.stringify(payload))
 })}finally{busy=false}
}

const origin=process.env.STUDIO_CHECK==='1'?'http://127.0.0.1:8188':'http://127.0.0.1:8088'
const crypto=require('crypto'),assert=require('assert')
const base=origin+'/api/'
async function run(){
 const body=JSON.stringify({name:'demo'+crypto.randomBytes(8).toString('hex'),password:crypto.randomBytes(20).toString('hex')})
 const post={method:'POST',headers:{'Content-Type':'application/json','X-Studio':'1'},body}
 assert.equal((await fetch(base+'register',post)).status,200)
 const session=await fetch(base+'login',post)
 assert.equal(session.status,200)
 const headers={cookie:session.headers.get('set-cookie').split(';')[0]}
 const anon=await fetch(base+'jobs')
 console.log('anonymous',anon.status,'CSP',anon.headers.get('Content-Security-Policy'))
 assert.equal(anon.status,401)
 const bot=await fetch(base+'jobs',{headers:{...headers,'User-Agent':'StudioTestBot'}})
 console.log('declared automation',bot.status)
 assert.equal(bot.status,403)
 const waf=await fetch(base+'jobs',{headers:{...headers,'User-Agent':'sqlmap'}})
 console.log('CRS scanner user-agent fixture',waf.status)
 assert.equal(waf.status,403)
 const results={}
 for(let i=0;i<220;i++){
   const r=await fetch(base+'jobs',{headers})
   await r.text()
   results[r.status]=(results[r.status]||0)+1
   if(r.status===429)break
 }
 console.log('bounded read burst',results)
 assert(results[429])
}
run().catch(e=>{console.error(e.message);process.exitCode=1})

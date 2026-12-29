const origin=process.env.STUDIO_CHECK==='1'?'http://127.0.0.1:8188':'http://127.0.0.1:8088'
const {chromium}=require('../.tools/node_modules/playwright-core')
const fs=require('fs'),crypto=require('crypto'),assert=require('assert')
const validation=process.env.STUDIO_CHECK==='1'
const dashboard=validation?'http://127.0.0.1:3108':'http://127.0.0.1:3008'
async function main(){
 const browser=await chromium.launch({channel:'msedge'})
 try{
 const page=await browser.newPage({viewport:{width:1540,height:1050}})
 page.setDefaultTimeout(12000)
 const shot=name=>page.screenshot({path:'evidence/'+name+'.png',fullPage:true})
 if(process.argv[2]==='grafana'){
 await page.goto(dashboard+'/login')
 assert.equal(new URL(page.url()).origin,dashboard)
 await page.fill('input[name=user]','admin')
 await page.fill('input[name=password]',fs.readFileSync(validation?'.tools/validation.env':'.env','utf8').split(/\r?\n/).find(x=>x.startsWith('GRAFANA=')).slice(8))
 await page.click('button[type=submit]')
 await page.waitForURL(url=>!url.pathname.startsWith('/login'))
 await page.goto(dashboard+'/d/framewell/studio?kiosk')
 await page.waitForTimeout(7500)
 console.log((await page.locator('body').innerText()).slice(0,450))
 await shot('monitoring/dashboard')
 }else if(process.argv[2]==='alert'){
 await page.goto(validation?'http://127.0.0.1:9193/#/alerts':'http://127.0.0.1:9093/#/alerts')
 await page.waitForTimeout(2500)
 const content=await page.locator('body').innerText()
 console.log(content.slice(0,300))
 assert.match(content,/JourneyBroken|TrafficBurst|DeniedBurst|QueueBacklog|WorkerDown/)
 await shot('monitoring/firing')
 }else{
 const report=[]
 const pwd=crypto.randomBytes(20).toString('hex')
 page.on('response',r=>{
  const u=new URL(r.url())
  assert.equal(u.origin,origin)
  assert(!u.search&&!u.href.includes(pwd))
  report.push([r.status(),u.pathname])
 })
 await page.goto(origin)
 await page.click('text=Create an account')
 await page.fill('[name=name]','demo'+crypto.randomBytes(6).toString('hex'))
 await page.fill('[name=password]',pwd)
 await page.click('text=Register')
 await page.fill('[name=product]','Luna lamp')
 await page.fill('textarea','Warm light on walnut. Fictional demo.')
 await page.click('text=Generate video')
 await page.waitForSelector('[data-job]')
 const script=await page.locator('script[src]').first().getAttribute('src')
 const code=await page.evaluate(async url=>(await fetch(url)).text(),script)
 const flags=['localhost:8000','postgresql+','redis://','[fail]','SIGNING','BEGIN PRIVATE KEY','postgres://','WORKPASS','APIPASS','ROOTPASS','PRIVATE_PROMPT','probe_monitor']
 assert(!flags.some(x=>code.includes(x)))
 assert(!(await page.evaluate(()=>document.cookie.includes('session='))))
 await page.waitForSelector('text=View simulated output',{timeout:160000})
 const artifact=await page.getByText('View simulated output').first().getAttribute('href')
 const receipt=await page.evaluate(async path=>{const response=await fetch(path);return [response.status,await response.text()]},artifact)
 assert.equal(receipt[0],200)
 assert(receipt[1].startsWith('Simulated video'))
 await page.getByRole('button',{name:'Play preview'}).first().click()
 await page.waitForFunction(()=>{const v=document.querySelector('video');return v && v.currentTime>1 && !v.paused && v.videoWidth>0})
 const preview=await page.locator('video').evaluate(v=>({duration:v.duration,secondsPlayed:v.currentTime,width:v.videoWidth,height:v.videoHeight}))
 await shot('security/studio')
 await page.click('text=Sign out')
 await page.waitForSelector('text=Welcome back')
 fs.writeFileSync('evidence/security/browser.json',JSON.stringify({requests:report,bundleBytes:code.length,flagMatches:0,httpOnly:true,preview},null,2))
 }
 }finally{await browser.close()}
}
main().catch(e=>{console.error('Browser verification failed:',e.name);process.exitCode=1})

const {chromium}=require('playwright-core')
let healthy=0
require('http').createServer((req,res)=>{
 res.setHeader('Content-Type','text/plain; version=0.0.4')
 res.end('studio_journey '+healthy+'\n')
}).listen(9102)
async function check(){
 let browser
 try{
  browser=await chromium.launch({executablePath:'/usr/bin/chromium',args:['--unsafely-treat-insecure-origin-as-secure=http://gateway:8080']})
  const page=await browser.newPage()
  page.setDefaultTimeout(12000)
  await page.goto('http://gateway:8080')
  await page.fill('[name=name]','probe_monitor')
  await page.fill('[name=password]',process.env.PROBE)
  await page.click('button:text-is("Sign in")')
  await page.fill('[name=product]','Synthetic check')
  await page.fill('textarea','Availability monitor')
  if(require('fs').existsSync('/tmp/broken')){
    await page.route('**/api/generate',route=>route.abort())
  }
  const response=page.waitForResponse(r=>r.url()==='http://gateway:8080/api/generate')
  await page.click('button:text-is("Generate video")')
  const {id}=await (await response).json()
  await page.locator('[data-job="'+id+'"]').getByText('completed',{exact:true}).waitFor({timeout:140000})
  healthy=1
 }catch{healthy=0}
 finally{await browser?.close();console.log(JSON.stringify({journey:healthy}));setTimeout(check,30000)}
}
check()

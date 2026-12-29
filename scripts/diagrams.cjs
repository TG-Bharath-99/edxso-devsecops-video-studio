const fs=require('fs'),{chromium}=require('../.tools/node_modules/playwright-core')
async function draw(){
 const browser=await chromium.launch({channel:'msedge'})
 try{
 const page=await browser.newPage({viewport:{width:1600,height:1000},deviceScaleFactor:1.5})
 await page.setContent('<style>body{font-family:Arial}main{padding:35px}h1{color:#282359;text-transform:capitalize}svg{max-width:100%!important}</style><main><h1></h1><div></div></main>')
 await page.addScriptTag({path:'.tools/node_modules/mermaid/dist/mermaid.min.js'})
 const folder='docs/architecture/'
 for(const file of fs.readdirSync(folder).filter(f=>f.endsWith('.mmd'))){
 const name=file.slice(0,-4)
 await page.evaluate(async ([title,code])=>{
 mermaid.initialize({startOnLoad:false,theme:'neutral'})
 document.querySelector('h1').innerText=title.replaceAll('-',' ')
 document.querySelector('div').innerHTML=(await mermaid.render('figure',code)).svg
 },[name,fs.readFileSync(folder+file,'utf8')])
 await page.locator('main').screenshot({path:folder+name+'.png'})
 console.log(name)
 }
 }finally{await browser.close()}
}
draw()

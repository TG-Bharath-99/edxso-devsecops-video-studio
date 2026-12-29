const fs=require('fs')
const {chromium}=require('../.tools/node_modules/playwright-core')
async function render(){
 const b=await chromium.launch({channel:'msedge'})
 try{
 const page=await b.newPage()
 const path='docs/reports/postmortem'
 const html=fs.readFileSync(path+'.md','utf8').split(/\r?\n---\r?\n/).map((part,i)=>'<section><small>EDXSO　 /　 INCIDENT REVIEW　　　　　　　　　 0'+(i+1)+'　/　03</small>'+part.trim().split(/\r?\n\r?\n/).map(t=>{
 const tag=t.startsWith('# ')?'h1':t.startsWith('## ')?'h2':'p'
 return '<'+tag+'>'+t.replace(/^#+ /,'').replace(/\*\*(.*?)\*\*/g,'<b>$1</b>')+'</'+tag+'>'
 }).join('')+'</section>').join('')
 await page.setContent('<style>section+section{break-before:page}body{font:11pt/1.45 Arial;color:#23324b}small,b,h2{color:#5142af}h1{font-size:24pt;line-height:1.1}h2{font-size:14pt}p{margin:10px 0}</style>'+html)
 await page.pdf({path:path+'.pdf',format:'A4',margin:{top:'19mm',bottom:'18mm',left:'18mm',right:'18mm'}})
 }finally{await b.close()}
}
render()

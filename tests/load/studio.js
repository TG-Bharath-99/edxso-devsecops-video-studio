import http from 'k6/http'
import {check,fail} from 'k6'
import crypto from 'k6/crypto'
import {Trend,Rate} from 'k6/metrics'
const accepted=new Trend('accept_ms',true), errors=new Rate('accept_errors')
const base='http://gateway:8080/api/'
const headers={'Content-Type':'application/json','X-Studio':'1'}
export const options={
 scenarios:{burst:{executor:'per-vu-iterations',vus:50,iterations:1,maxDuration:'40s'}},
 userAgent:'Framewell-QA/1.0',summaryTrendStats:['avg','min','med','max','p(95)','p(99)'],
 thresholds:{accept_errors:['rate==0']},maxRedirects:0
}
export function setup(){
 const sessions=[]
 for(let i=0;i<50;i++){
  const id=crypto.sha256(Date.now()+'-'+i+'-'+Math.random(),'hex')
  const body=JSON.stringify({name:'load_'+__ENV.RUN+'_'+i,password:id})
  for(const path of ['register','login']){
   const r=http.post(base+path,body,{headers})
   if(r.status!==200)fail(path+' returned '+r.status)
   if(path==='login')sessions.push([r.cookies.session[0].value,id.slice(0,32)])
  }
 }
 return sessions
}
export default function(sessions){
 const [session,id]=sessions[__VU-1]
 const r=http.post(base+'generate',JSON.stringify({product:'Demo lamp',brief:'Fictional test'}),{
 headers:{...headers,'Idempotency-Key':id},cookies:{session}})
 accepted.add(r.timings.duration)
 errors.add(!check(r,{'accepted':x=>x.status===202 && !!x.json('id')}))
}

export function handleSummary(data){
 const safe={metrics:data.metrics}
 const output=JSON.stringify(safe,null,2)
 return {['/out/'+__ENV.LABEL+'.json']:output, stdout:output}
}

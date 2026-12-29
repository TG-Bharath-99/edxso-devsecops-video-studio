export async function call(path,data,key){
 const response=await fetch('/api/'+path,{method:data?'POST':'GET',
 headers:{'Content-Type':'application/json','X-Studio':'1',...(key?{'Idempotency-Key':key}:{})},
 body:JSON.stringify(data)})
 const json=await response.json().catch(()=>({}))
 if(response.status===403 && json.detail?.question){
   throw Object.assign(new Error('Complete the verification below'),{challenge:json.detail})
 }
 if(!response.ok) throw Object.assign(new Error(typeof json.detail==='string'?json.detail:'Check your input or try again shortly'),{status:response.status})
 return json
}

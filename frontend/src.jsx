import React,{useState,useEffect,useRef} from 'react'
import {createRoot} from 'react-dom/client'
import {call} from './client'
import './style.css'

function Studio(){
 const [me,set]=useState(undefined),[register,toggle]=useState(false),[error,warn]=useState(''),[busy,lock]=useState(false)
 const [preview,selectPreview]=useState(null)
 const [challenge,ask]=useState(null)
 const key=useRef(null)
 async function refresh(){
   try{set(await call('jobs'))}
   catch(e){if(e.status===401)set(null);else warn(e.message)}
 }
 useEffect(()=>{refresh()},[])
 useEffect(()=>{if(me){const t=setInterval(refresh,4000);return()=>clearInterval(t)}},[!!me])
 async function run(fn){
   lock(true);warn('')
   try{await fn();await refresh()}catch(e){ask(e.challenge||null);warn(e.message)}finally{lock(false)}
 }
 function submit(e){
   e.preventDefault()
   const form=e.currentTarget, data=Object.fromEntries(new FormData(form))
   run(async()=>{
     if(me){
       key.current??=crypto.randomUUID()
       await call('generate',data,key.current)
       key.current=null;form.reset()
     }else{
       if(register){await call('register',data);toggle(false)}
       await call('login',{...data,challenge:challenge?.id})
       ask(null)
     }
   })
 }
 return <main className="max-w-6xl mx-auto px-6 pb-16">
 <header className="flex justify-between items-center py-6 border-b border-white/10"><strong className="text-xl tracking-tight"><b>◩</b> Framewell</strong>
 {me?<button className="ghost" disabled={busy} onClick={()=>run(async()=>{await call('logout',{});selectPreview(null);set(null)})}>Sign out · {me.name}</button>:<small>VIDEO STUDIO / DEMO</small>}</header>
 {error&&<p role="alert" className="bg-red-950 p-4 rounded-xl mt-4">{error}</p>}
 {me===undefined&&!error?<p>Loading studio…</p>:!me?<section className="grid md:grid-cols-2 gap-12 items-center min-h-[75vh]">
 <div><small>AI VIDEO STUDIO</small><h1>From product<br/>to <em>motion.</em></h1><p>Explore a simulated video production studio with fictional products and demo credits.</p></div>
 <form onSubmit={submit}><h2>{register?'Create account':'Welcome back'}</h2>
 <label>Username<input required name="name" pattern="[a-zA-Z0-9_]{3,40}" placeholder="studio_name"/></label>
 <label>Password<input required name="password" type="password" minLength="12" placeholder="12 or more characters"/></label>
 {challenge&&!register&&<label key={challenge.id}>{challenge.question}<input name="answer" required inputMode="numeric" maxLength="3"/></label>}
 <button disabled={busy}>{register?'Register':'Sign in'}</button>
 <button className="ghost" type="button" onClick={()=>{ask(null);toggle(!register)}}>{register?'Return to login':'Create an account'}</button></form></section>:
 <><div className="flex flex-wrap justify-between items-center my-10"><h1>Studio<em>.</em></h1><p><b>{me.available}</b> available　 /　 {me.reserved} reserved</p></div>
 <section className="grid md:grid-cols-[2fr_3fr] gap-6 items-start"><form onSubmit={submit} onChange={()=>key.current=null}>
 <small>SIMULATED GENERATION</small><h2>New video</h2>
 <label>Product<input required name="product" maxLength="80" placeholder="Luna desk lamp"/></label>
 <label>Creative brief<textarea name="brief" required maxLength="500" rows="5" placeholder="A soft pool of light spreads across a walnut desk…"/></label>
 <button disabled={busy||!me.available}>{busy?'Sending…':'Generate video'}</button></form>
 <article><h2>Recent productions</h2>{!me.jobs.length&&<p>Your first video job will appear here.</p>}
 {me.jobs.map(j=><div key={j.id} data-job={j.id} className="py-4 border-t border-white/10"><div className="flex justify-between gap-4"><strong>{j.product}</strong><b>{j.status}</b></div>
 <p>{new Date(j.created).toLocaleString()} · Attempt {j.attempt}</p>
 {j.status==='processing'&&<progress aria-label="Rendering"/>}
 {j.status==='completed'&&<>
 <div className="flex flex-wrap items-center gap-4 mt-3">
 <button className="preview-toggle" aria-expanded={preview===j.id} onClick={()=>selectPreview(preview===j.id?null:j.id)}>
 {preview===j.id?'Close preview':'Play preview'}</button>
 <a href={'/api/jobs/'+j.id+'/artifact'}>View simulated output ↗</a></div>
 {preview===j.id&&<figure className="mt-4">
 <video className="rounded-xl w-full" controls autoPlay muted loop playsInline aria-label="Simulated Luna lamp sample"
 src={'/api/jobs/'+j.id+'/preview'} onError={()=>warn('Preview unavailable. Please sign in again or retry later.')}/>
 <figcaption className="text-sm text-violet-200 mt-2">Simulated preview. All products use this fictional sample.</figcaption>
 </figure>}</>}
 {j.status==='failed'&&<button disabled={busy} onClick={()=>run(()=>call('jobs/'+j.id+'/retry',{}))}>Retry</button>}</div>)}</article></section>
 <article className="mt-6"><h2>Credit activity</h2>{!me.ledger.length&&<p>No transactions yet.</p>}{me.ledger.map(l=><p key={l.job+l.event}>{new Date(l.created).toLocaleString()} · {l.job.slice(0,8)} · {l.event}</p>)}</article></>}
 </main>
}
createRoot(document.getElementById('root')).render(<Studio/>)

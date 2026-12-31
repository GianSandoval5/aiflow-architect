'use client';
import {useState} from 'react';
export default function Home(){
 const [mode,setMode]=useState('chat'),[role,setRole]=useState('architecture'),[prompt,setPrompt]=useState(''),[answer,setAnswer]=useState(''),[status,setStatus]=useState(''),[busy,setBusy]=useState(false),[sources,setSources]=useState<string[]>([]);
 async function run(){
  setBusy(true);setAnswer('');setSources([]);setStatus('');
  try {
   const path=mode==='chat'?'chat':mode==='knowledge'?'knowledge/query':'agents/run';
   const res=await fetch('/api/v1/'+path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(mode==='agent'?{prompt,role}:{prompt})});
   const data=await res.json();if(!res.ok)throw Error(typeof data.detail==='string'?data.detail:'Request failed');
   setAnswer(data.answer);setSources((data.sources||[]).map((s:{id:string})=>s.id));
  }catch(e){setStatus(e instanceof Error?e.message:'Request failed')}finally{setBusy(false)}
 }
 async function upload(file:File){
  setBusy(true);setStatus('');
  try{const body=new FormData();body.append('file',file);const res=await fetch('/api/v1/documents/upload',{method:'POST',body});const data=await res.json();if(!res.ok)throw Error(typeof data.detail==='string'?data.detail:'Upload failed');setStatus('Indexed '+data.chunks+' chunks. Document: '+data.id)}catch(e){setStatus(e instanceof Error?e.message:'Upload failed')}finally{setBusy(false)}
 }
 return <main><header><span>AIFlow / Architect</span><small>Local AI workspace</small></header><h1>Intelligence workspace</h1><p>Generate, retrieve and analyze with specialized AI agents.</p><section><nav>{['chat','knowledge','agent'].map(m=><button key={m} className={mode===m?'active':''} onClick={()=>setMode(m)} disabled={busy}>{m}</button>)}</nav>{mode==='agent'&&<label>Specialist <select value={role} onChange={e=>setRole(e.target.value)}><option>architecture</option><option>security</option><option>research</option></select></label>}<label>Prompt<textarea value={prompt} onChange={e=>setPrompt(e.target.value)} maxLength={12000} placeholder="Ask a question..."/></label><button className="active" disabled={busy||!prompt.trim()} onClick={run}>{busy?'Processing…':'Run request'}</button>{answer&&<article><h2>Response</h2><p className="answer">{answer}</p>{sources.length>0&&<p>Sources: {sources.join(', ')}</p>}</article>}</section><section><h2>Knowledge ingestion</h2><label>Upload PDF or TXT<input type="file" accept=".pdf,.txt" disabled={busy} onChange={e=>{const file=e.target.files?.[0];if(file)void upload(file);e.target.value=''}}/></label></section><p role="status">{status}</p></main>
}

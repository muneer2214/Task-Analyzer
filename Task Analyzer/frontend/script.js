document.getElementById('analyze').addEventListener('click', async ()=>{
 const bulk=document.getElementById('bulk').value;
 let tasks=[];
 try{ tasks=JSON.parse(bulk);}catch(e){alert('Invalid JSON'); return;}
 const strat=document.getElementById('strategy').value;
 const res=await fetch('/api/tasks/analyze/?strategy='+strat,{
  method:'POST',
  headers:{'Content-Type':'application/json'},
  body: JSON.stringify({tasks})
 });
 const data=await res.json();
 const out=document.getElementById('results');
 out.innerHTML='';
 data.tasks.forEach(t=>{
   const d=document.createElement('div');
   d.className='task';
   d.innerHTML=`<b>${t.title}</b> score=${t.score}<div>${t.rationale}</div>`;
   out.appendChild(d);
 });
});

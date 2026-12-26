const $=id=>document.getElementById(id);let current=null;
const esc=s=>String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
function toast(s){$("toast").textContent=s;$("toast").classList.add("show");setTimeout(()=>$("toast").classList.remove("show"),2600)}
function counts(){let c=$("code").value;$("lines").textContent=(c?c.split(/\r\n|\r|\n/).length:0)+" lines";$("chars").textContent=c.length+" characters"}
$("code").addEventListener("input",counts);
$("file").addEventListener("change",async e=>{let f=e.target.files[0];if(!f)return;if(!f.name.endsWith(".py"))return toast("Select a .py file");$("code").value=await f.text();counts()});
$("sample").onclick=async()=>{let r=await fetch("/sample.py");$("code").value=await r.text();counts()};
async function history(){let r=await fetch("/api/reviews"),d=await r.json();$("history").innerHTML=d.reviews.length?d.reviews.slice(0,8).map(x=>`<button class="history-item" data-id="${x.id}">Review #${x.id} · ${esc(x.level)}<small>${new Date(x.created_at).toLocaleString()}</small></button>`).join(""):"No reviews yet.";document.querySelectorAll("[data-id]").forEach(b=>b.onclick=()=>load(+b.dataset.id))}
async function load(id){let r=await fetch("/api/reviews/"+id);show(await r.json())}
function show(item){current=item;let r=item.result,s=r.summary; $("results").hidden=false;
$("summary").innerHTML=[["Total",s.total],...Object.entries(s.by_severity).map(([k,v])=>[k,v])].map(([k,v])=>`<div class="stat"><b>${v}</b><small>${esc(k)}</small></div>`).join("");
$("assessment").textContent=r.overall_assessment||"Static analysis completed.";
draw();$("results").scrollIntoView({behavior:"smooth"})}
function draw(){let fs=current.result.findings,filter=$("filter").value;if(filter!=="all")fs=fs.filter(f=>f.category===filter);
$("findings").innerHTML=fs.length?fs.map(f=>`<article class="finding"><span class="sev ${esc(f.severity)}">${esc(f.severity.toUpperCase())}</span><h4>${esc(f.title)}</h4><small>${esc(f.category)} · line ${f.line||"n/a"} · ${esc(f.source||"static")}</small><p>${esc(f.explanation)}</p><p class="suggest"><b>Suggested improvement:</b> ${esc(f.suggestion)}</p>${f.snippet?`<code>${esc(f.snippet)}</code>`:""}</article>`).join(""):"<div class='panel'>No findings in this category.</div>"}
$("filter").onchange=draw;
$("review").onclick=async()=>{let code=$("code").value;if(!code.trim())return toast("Paste Python code first.");let b=$("review");b.disabled=true;b.textContent="Reviewing…";try{let r=await fetch("/api/reviews",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({code,level:$("level").value,use_llm:$("llm").checked})});let d=await r.json();if(!r.ok)throw Error(d.error);show(d);await history();toast("Review saved.")}catch(e){toast(e.message)}finally{b.disabled=false;b.textContent="Run code review →"}};
$("md").onclick=()=>current&&(location.href=`/api/reviews/${current.id}/export?format=md`);
$("pdf").onclick=()=>current&&(location.href=`/api/reviews/${current.id}/export?format=pdf`);
fetch("/api/health").then(r=>r.json()).then(d=>$("status").textContent=d.llm_configured?"OpenAI key configured":"Static analysis ready").catch(()=>$("status").textContent="Service unavailable");
history();counts();

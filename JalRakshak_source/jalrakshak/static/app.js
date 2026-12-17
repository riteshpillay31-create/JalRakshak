const F=["ph","turbidity","tds","hardness","nitrate","chlorine","coliform"];
document.querySelectorAll(".tab").forEach(b=>b.onclick=()=>{
 document.querySelectorAll(".tab,.panel").forEach(e=>e.classList.remove("active"));
 b.classList.add("active");document.getElementById(b.dataset.t).classList.add("active");
 if(b.dataset.t==="dash")loadDash();});
const P={good:[7.3,0.4,280,140,8,0.4,0],mid:[7.9,3.2,780,320,38,0.1,0],bad:[5.6,9.5,1450,480,62,0,1]};
function preset(k){F.forEach((f,i)=>document.getElementById(f).value=P[k][i]);predict();}
async function predict(){
 const body={};F.forEach(f=>body[f]=document.getElementById(f).value);
 const r=await fetch("/api/predict",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(body)});
 const d=await r.json(),el=document.getElementById("result");el.className="result "+(d.risk||"");
 if(d.error){el.innerHTML=d.error;return;}
 const icon={Safe:"&#9989;",Caution:"&#9888;&#65039;",Unsafe:"&#10060;"}[d.risk];
 el.innerHTML=`<div class="badge">${icon} ${d.risk} to drink</div><div>AI confidence: <b>${d.confidence}%</b></div>
 <div class="pb">${Object.entries(d.probabilities).map(([k,v])=>`<div>${k}: ${v}%</div>`).join("")}</div>
 ${d.issues.length?"<b>Issues found</b><ul>"+d.issues.map(i=>`<li>${i}</li>`).join("")+"</ul>":""}
 <b>Recommended actions</b><ul>${d.advice.map(i=>`<li>${i}</li>`).join("")}</ul>`;}
async function sendReport(){
 const b={area:area.value,issue:issue.value,note:note.value};
 const r=await fetch("/api/report",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(b)});
 const d=await r.json();rmsg.textContent=d.error?d.error:"Report submitted. Thank you - total reports: "+d.total;rmsg.style.color=d.error?"#d33":"";if(!d.error){area.value="";note.value="";}}
async function loadDash(){
 const r=await (await fetch("/api/reports")).json();
 const areas={};r.forEach(x=>areas[x.area]=(areas[x.area]||0)+1);
 const top=Object.entries(areas).sort((a,b)=>b[1]-a[1]),mx=top.length?top[0][1]:1;
 stats.innerHTML=`<div class="stat"><b>${r.length}</b>Total reports</div><div class="stat"><b>${top.length}</b>Areas affected</div><div class="stat"><b>${top.length?top[0][0]:"-"}</b>Highest-risk area</div>`;
 bars.innerHTML="<h3>Reports by area</h3>"+top.map(([a,c])=>`<div class="bar"><span class="n">${a}</span><i style="width:${c/mx*300}px"></i> ${c}</div>`).join("");
 rtable.innerHTML="<tr><th>Time</th><th>Area</th><th>Problem</th><th>Details</th></tr>"+r.slice().reverse().slice(0,8).map(x=>`<tr><td>${x.time}</td><td>${x.area}</td><td>${x.issue}</td><td>${x.note}</td></tr>`).join("");}
async function ask(){
 const t=q.value.trim();if(!t)return;log.innerHTML+=`<div class="me">${t.replace(/</g,"&lt;")}</div>`;q.value="";
 const d=await (await fetch("/api/chat",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({message:t})})).json();
 log.innerHTML+=`<div class="bot">${d.reply}</div>`;log.scrollTop=log.scrollHeight;}

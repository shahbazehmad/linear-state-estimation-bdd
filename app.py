from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from typing import Optional
from lse.service import run

app = FastAPI(title="Linear state estimation demo")

PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Linear PMU State Estimation</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4"></script>
<style>
:root{--bg:#f6f7f9;--card:#fff;--ink:#1d2433;--mute:#64708a;--blue:#2f6fed;--red:#e5484d;--green:#2e9e6b;--amber:#d98e04}
*{box-sizing:border-box}body{margin:0;font-family:system-ui,-apple-system,Segoe UI,sans-serif;background:var(--bg);color:var(--ink)}
header{padding:18px 22px;background:#1f3a5f;color:#fff}header h1{margin:0;font-size:1.25rem}header p{margin:4px 0 0;opacity:.85;font-size:.9rem}
main{max-width:1200px;margin:0 auto;padding:16px;display:grid;grid-template-columns:300px 1fr;gap:16px}
@media(max-width:860px){main{grid-template-columns:1fr}}
.card{background:var(--card);border-radius:10px;padding:14px;box-shadow:0 1px 3px rgba(0,0,0,.08)}
.card h2{margin:0 0 8px;font-size:.95rem}
label{display:block;font-size:.82rem;color:var(--mute);margin:10px 0 3px}
select,input[type=number]{width:100%;padding:7px;border:1px solid #cfd5e1;border-radius:6px;font-size:.9rem}
input[type=range]{width:100%}
button{width:100%;margin-top:14px;padding:10px;border:0;border-radius:8px;background:var(--blue);color:#fff;font-size:.95rem;cursor:pointer}
button:disabled{opacity:.6}
.row{display:flex;align-items:center;gap:8px;margin-top:10px;font-size:.85rem}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin-bottom:14px}
.kpi{background:var(--card);border-radius:10px;padding:10px 12px;box-shadow:0 1px 3px rgba(0,0,0,.08)}
.kpi small{color:var(--mute);display:block;font-size:.72rem}.kpi b{font-size:1.1rem}
.ok{color:var(--green)}.bad{color:var(--red)}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:14px}@media(max-width:1100px){.grid{grid-template-columns:1fr}}
.chart{position:relative;height:260px}
#msg{color:var(--mute);font-size:.85rem;margin-top:10px}
svg text{font-size:10px;fill:#1d2433}
.legend{font-size:.75rem;color:var(--mute);margin-top:6px}
.dot{display:inline-block;width:10px;height:10px;border-radius:50%;margin:0 4px 0 10px;vertical-align:middle}
</style></head><body>
<header><h1>Linear PMU State Estimation</h1>
<p>Weighted least squares, chi-square and normalized residual bad data handling, L-index uncertainty</p></header>
<main>
<aside class="card">
<h2>Controls</h2>
<label>Test system</label>
<select id="cs"><option value="ieee14">IEEE 14-bus</option><option value="synthetic14">Synthetic 14-bus</option></select>
<label>PMU placement</label>
<select id="pmu"><option value="full">Full (buses 1,2,4,6,9,12)</option><option value="medium">Medium (buses 1,6,9)</option><option value="sparse">Sparse (bus 1)</option></select>
<label>Voltage noise sigma: <span id="svv">0.002</span> p.u.</label>
<input type="range" id="sv" min="0.0005" max="0.02" step="0.0005" value="0.002">
<label>Current noise sigma: <span id="siv">0.004</span> p.u.</label>
<input type="range" id="si" min="0.0005" max="0.04" step="0.0005" value="0.004">
<div class="row"><input type="checkbox" id="bad" checked><span>Inject bad data</span></div>
<label>Measurement index (0-51)</label><input type="number" id="bi" value="9" min="0" max="51">
<label>Error size: <span id="bsv">0.15</span> p.u.</label>
<input type="range" id="bs" min="-0.5" max="0.5" step="0.01" value="0.15">
<label>Monte Carlo runs</label><input type="number" id="mc" value="100" min="0" max="300">
<button id="run" onclick="go()">Run simulation</button>
<div id="msg"></div>
</aside>
<section>
<div class="kpis" id="kpis"></div>
<div class="grid">
<div class="card"><h2>Network: PMUs and L-index</h2><div id="net"></div>
<div class="legend"><span class="dot" style="background:#9aa0a6"></span>generator<span class="dot" style="background:#2e9e6b"></span>low L<span class="dot" style="background:#e5484d"></span>high L<span class="dot" style="background:#fff;border:2px solid #2f6fed"></span>PMU bus</div></div>
<div class="card"><h2>Bus voltage magnitude</h2><div class="chart"><canvas id="c1"></canvas></div></div>
<div class="card"><h2>Voltage error per bus</h2><div class="chart"><canvas id="c2"></canvas></div></div>
<div class="card"><h2>Normalized residuals</h2><div class="chart"><canvas id="c3"></canvas></div></div>
<div class="card"><h2>L-index and uncertainty (3 sigma)</h2><div class="chart"><canvas id="c4"></canvas></div></div>
<div class="card"><h2>Bus voltage angle</h2><div class="chart"><canvas id="c5"></canvas></div></div>
</div></section></main>
<script>
const $=id=>document.getElementById(id);
const charts={};
function mk(id,cfg){if(charts[id])charts[id].destroy();cfg.options=Object.assign({responsive:true,maintainAspectRatio:false,animation:false},cfg.options||{});charts[id]=new Chart($(id),cfg);}
[["sv","svv"],["si","siv"],["bs","bsv"]].forEach(p=>$(p[0]).oninput=()=>$(p[1]).textContent=$(p[0]).value);
function kpi(t,v,cls){return '<div class="kpi"><small>'+t+'</small><b class="'+(cls||'')+'">'+v+'</b></div>';}
async function go(){
 const q=new URLSearchParams({case:$("cs").value,pmu_set:$("pmu").value,sigma_v:$("sv").value,sigma_i:$("si").value,mc_runs:$("mc").value,bad_size:$("bs").value});
 if($("bad").checked)q.set("bad_index",$("bi").value);
 $("run").disabled=true;$("msg").textContent="Running...";
 try{const r=await fetch("/api/run?"+q);const d=await r.json();render(d);}
 catch(e){$("msg").textContent="Request failed: "+e;}
 $("run").disabled=false;
}
function render(d){
 if(!d.observable){$("msg").textContent=d.message;return;}
 const bus=Array.from({length:d.n_bus},(_,i)=>i+1);
 const inj=d.injected_index;
 $("msg").textContent=(inj!==undefined?("Injected error at "+d.labels[inj]+" (index "+inj+"). "):"No bad data injected. ")+d.n_meas+" measurements, "+d.n_states+" states.";
 const rem=d.lnr_removed.map(i=>d.labels[i]).join(", ")||"none";
 $("kpis").innerHTML=kpi("Chi-square J / threshold",d.chi2_J.toFixed(1)+" / "+d.chi2_threshold.toFixed(1),d.chi2_detected?"bad":"ok")
  +kpi("Bad data detected",d.chi2_detected?"Yes":"No",d.chi2_detected?"bad":"ok")
  +kpi("Removed by LNR",rem)
  +kpi("Max error (raw)",d.max_voltage_error_pu.toFixed(4)+" p.u.")
  +kpi("Max error (after LNR)",d.max_voltage_error_after_pu.toFixed(4)+" p.u.","ok");
 const v=d.voltages;
 mk("c1",{type:"line",data:{labels:bus,datasets:[
  {label:"True",data:v.true_mag,borderColor:"#1d2433",pointRadius:3,tension:0},
  {label:"Estimate (raw)",data:v.raw_mag,borderColor:"#e5484d",borderDash:[5,4],pointRadius:2,tension:0},
  {label:"Estimate (after LNR)",data:v.clean_mag,borderColor:"#2e9e6b",pointRadius:2,tension:0}]},
  options:{scales:{x:{title:{display:true,text:"Bus"}},y:{title:{display:true,text:"|V| (p.u.)"}}}}});
 mk("c5",{type:"line",data:{labels:bus,datasets:[
  {label:"True",data:v.true_ang,borderColor:"#1d2433",pointRadius:3,tension:0},
  {label:"Estimate (raw)",data:v.raw_ang,borderColor:"#e5484d",borderDash:[5,4],pointRadius:2,tension:0},
  {label:"Estimate (after LNR)",data:v.clean_ang,borderColor:"#2e9e6b",pointRadius:2,tension:0}]},
  options:{scales:{x:{title:{display:true,text:"Bus"}},y:{title:{display:true,text:"Angle (deg)"}}}}});
 mk("c2",{type:"bar",data:{labels:bus,datasets:[
  {label:"Raw",data:d.error_by_bus.raw,backgroundColor:"#e5484d"},
  {label:"After LNR",data:d.error_by_bus.clean,backgroundColor:"#2e9e6b"}]},
  options:{scales:{x:{title:{display:true,text:"Bus"}},y:{title:{display:true,text:"|error| (p.u.)"}}}}});
 const nr=d.norm_residuals;
 mk("c3",{type:"bar",data:{labels:d.labels,datasets:[
  {label:"Normalized residual",data:nr,backgroundColor:nr.map((_,i)=>i===inj?"#e5484d":"#9db7f5")},
  {type:"line",label:"Threshold (3)",data:nr.map(()=>3),borderColor:"#1d2433",borderDash:[6,4],pointRadius:0}]},
  options:{scales:{x:{ticks:{display:false},title:{display:true,text:"Measurement"}},y:{title:{display:true,text:"rN"}}}}});
 const li=d.l_index, lb=li.buses.map(b=>b+1);
 const hi=li.true.map((x,i)=>x+3*(li.std?li.std[i]:0)), lo=li.true.map((x,i)=>x-3*(li.std?li.std[i]:0));
 mk("c4",{type:"line",data:{labels:lb,datasets:[
  {label:"L-index (true)",data:li.true,borderColor:"#2f6fed",pointRadius:3,tension:0},
  {label:"+3 sigma",data:hi,borderColor:"#d98e04",borderDash:[4,4],pointRadius:0,tension:0},
  {label:"-3 sigma",data:lo,borderColor:"#d98e04",borderDash:[4,4],pointRadius:0,tension:0}]},
  options:{scales:{x:{title:{display:true,text:"Load bus"}},y:{title:{display:true,text:"L"}}}}});
 drawNet(d);
}
function drawNet(d){
 const W=420,H=330,cx=W/2,cy=H/2,R=135,n=d.n_bus;
 const pos=Array.from({length:n},(_,i)=>{const a=2*Math.PI*i/n-Math.PI/2;return [cx+R*Math.cos(a),cy+R*Math.sin(a)];});
 const L={};d.l_index.buses.forEach((b,i)=>L[b]=d.l_index.true[i]);
 const lmax=Math.max(0.2,...d.l_index.true);
 let s='<svg viewBox="0 0 '+W+' '+H+'" width="100%">';
 d.branches.forEach(b=>{s+='<line x1="'+pos[b[0]][0]+'" y1="'+pos[b[0]][1]+'" x2="'+pos[b[1]][0]+'" y2="'+pos[b[1]][1]+'" stroke="#b7bfce" stroke-width="1.5"/>';});
 for(let i=0;i<n;i++){
  let fill="#9aa0a6";
  if(!d.gen_buses.includes(i)){const t=Math.min(1,L[i]/lmax);fill="rgb("+Math.round(46+t*183)+","+Math.round(158-t*86)+","+Math.round(107-t*30)+")";}
  const pmu=d.pmu_buses.includes(i);
  s+='<circle cx="'+pos[i][0]+'" cy="'+pos[i][1]+'" r="12" fill="'+fill+'" stroke="'+(pmu?"#2f6fed":"#fff")+'" stroke-width="'+(pmu?4:2)+'"/>';
  s+='<text x="'+pos[i][0]+'" y="'+(pos[i][1]+3.5)+'" text-anchor="middle" fill="#fff" style="fill:#fff;font-weight:600">'+(i+1)+'</text>';
 }
 $("net").innerHTML=s+'</svg>';
}
go();
</script></body></html>"""

@app.get("/", response_class=HTMLResponse)
def home():
    return PAGE

@app.get("/api/run")
def api_run(case: str = "ieee14", pmu_set: str = "full", sigma_v: float = 0.002,
            sigma_i: float = 0.004, bad_index: Optional[int] = None,
            bad_size: float = 0.15, mc_runs: int = 100):
    return run(pmu_set, sigma_v, sigma_i, bad_index, bad_size, mc_runs, case=case)

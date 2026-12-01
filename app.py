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
header{padding:18px 22px;background:#1f3a5f;color:#fff;display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap}
header h1{margin:0;font-size:1.25rem}header p{margin:4px 0 0;opacity:.85;font-size:.9rem}
.hbtn{background:#fff;color:#1f3a5f;border:0;border-radius:8px;padding:8px 12px;font-size:.85rem;cursor:pointer;width:auto;margin:0}
main{max-width:1200px;margin:0 auto;padding:16px;display:grid;grid-template-columns:300px 1fr;gap:16px}
@media(max-width:860px){main{grid-template-columns:1fr}}
.card{background:var(--card);border-radius:10px;padding:14px;box-shadow:0 1px 3px rgba(0,0,0,.08)}
.hd{display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:8px}
.card h2{margin:0;font-size:.95rem}
.info{width:auto;margin:0;padding:4px 9px;font-size:.75rem;border:1px solid #b8c6ee;background:#eef3ff;color:#2f6fed;border-radius:14px;cursor:pointer}
.help{display:none;background:#f3f6ff;border-left:3px solid #2f6fed;padding:10px 12px;margin:0 0 10px;font-size:.82rem;line-height:1.5;border-radius:4px}
.help.open{display:block}.help b{color:#1f3a5f}.help p{margin:0 0 6px}
.live{font-size:.8rem;color:#1d2433;background:#fafbfc;border:1px dashed #d3d9e6;border-radius:6px;padding:6px 8px;margin-top:8px}
label{display:block;font-size:.82rem;color:var(--mute);margin:10px 0 3px}
select,input[type=number]{width:100%;padding:7px;border:1px solid #cfd5e1;border-radius:6px;font-size:.9rem}
input[type=range]{width:100%}
button.run{width:100%;margin-top:14px;padding:10px;border:0;border-radius:8px;background:var(--blue);color:#fff;font-size:.95rem;cursor:pointer}
button:disabled{opacity:.6}
.row{display:flex;align-items:center;gap:8px;margin-top:10px;font-size:.85rem}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin-bottom:8px}
.kpi{background:var(--card);border-radius:10px;padding:10px 12px;box-shadow:0 1px 3px rgba(0,0,0,.08)}
.kpi small{color:var(--mute);display:block;font-size:.72rem}.kpi b{font-size:1.1rem}
.ok{color:var(--green)}.bad{color:var(--red)}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:14px}@media(max-width:1100px){.grid{grid-template-columns:1fr}}
.chart{position:relative;height:260px}
#msg{color:var(--mute);font-size:.85rem;margin-top:10px}
svg text{font-size:10px;fill:#1d2433}
.legend{font-size:.75rem;color:var(--mute);margin-top:6px}
.dot{display:inline-block;width:10px;height:10px;border-radius:50%;margin:0 4px 0 10px;vertical-align:middle}
.concepts{max-width:1200px;margin:0 auto;padding:0 16px 30px}
.concepts h2{font-size:1.05rem}
details{background:var(--card);border-radius:8px;padding:10px 14px;margin-bottom:8px;box-shadow:0 1px 3px rgba(0,0,0,.08)}
summary{cursor:pointer;font-weight:600;font-size:.9rem}
details p,details li{font-size:.85rem;line-height:1.55}
code{background:#eef0f4;padding:1px 5px;border-radius:4px;font-size:.82rem}
</style></head><body>
<header><div><h1>Linear PMU State Estimation</h1>
<p>Weighted least squares, chi-square and normalized residual bad data handling, L-index uncertainty</p></div>
<button class="hbtn" onclick="toggleAll()">Explain all graphs</button></header>
<main>
<aside class="card">
<div class="hd"><h2>Controls</h2><button class="info" onclick="tog('hc')">ⓘ Explain</button></div>
<div class="help" id="hc">
<p><b>Test system:</b> the IEEE 14-bus benchmark (published data, verify before citing) or a synthetic 14-bus network with made-up impedances.</p>
<p><b>PMU placement:</b> which buses have a voltage PMU. All 20 branch currents are always measured at the from-end. Fewer PMU buses means fewer measurements and less redundancy.</p>
<p><b>Noise sigma:</b> standard deviation of Gaussian measurement noise in per unit. Raise it to see larger errors and a wider L-index band.</p>
<p><b>Inject bad data:</b> adds a gross error of the chosen size to one of the 52 real-valued measurements (index 0-25 are real parts, 26-51 imaginary parts). Index 9 is the real part of the current on branch 2-4.</p>
<p><b>Monte Carlo runs:</b> how many times the noise is redrawn to measure the L-index uncertainty (0 disables the band).</p>
</div>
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
<button class="run" id="run" onclick="go()">Run simulation</button>
<div id="msg"></div>
</aside>
<section>
<div class="hd"><h2>Summary of this run</h2><button class="info" onclick="tog('hk')">ⓘ Explain</button></div>
<div class="help" id="hk">
<p><b>Chi-square J / threshold:</b> J is the sum of squared standardized residuals, a single number measuring how well the estimate fits all measurements. Under pure Gaussian noise J follows a chi-square distribution with m - n degrees of freedom (here 52 - 28 = 24). The threshold is the 99th percentile, so a clean run raises a false alarm only 1% of the time. J above the threshold means some data is inconsistent.</p>
<p><b>Bad data detected:</b> Yes when J exceeds the threshold. Detection says that something is wrong, not which measurement.</p>
<p><b>Removed by LNR:</b> the largest normalized residual procedure removes the most suspicious measurement, re-estimates, and repeats until all normalized residuals are below 3. It identifies which measurement was bad.</p>
<p><b>Max error:</b> the largest complex voltage error over all buses compared with the true state, before and after removal. This is only possible in a simulation, where the truth is known.</p>
</div>
<div class="kpis" id="kpis"></div>
<div class="grid">
<div class="card"><div class="hd"><h2>Network: PMUs and L-index</h2><button class="info" onclick="tog('h0')">ⓘ Explain</button></div>
<div class="help" id="h0">
<p><b>What you see:</b> each circle is a bus and each line a branch (line or transformer). The layout is a circle for readability, not a geographic map.</p>
<p><b>Colours:</b> grey buses are generators, which hold their voltage and are excluded from the L-index. Load buses shade from green to red with their L-index. The scale tops out at max(0.2, largest L), so colours are relative; a red bus here is still far from collapse if its L is small.</p>
<p><b>Blue ring:</b> a PMU measures the voltage phasor at this bus.</p>
</div>
<div id="net"></div>
<div class="legend"><span class="dot" style="background:#9aa0a6"></span>generator<span class="dot" style="background:#2e9e6b"></span>low L<span class="dot" style="background:#e5484d"></span>high L<span class="dot" style="background:#fff;border:2px solid #2f6fed"></span>PMU bus</div>
<div class="live" id="l0"></div></div>
<div class="card"><div class="hd"><h2>Bus voltage magnitude</h2><button class="info" onclick="tog('h1')">ⓘ Explain</button></div>
<div class="help" id="h1">
<p><b>What it shows:</b> the voltage magnitude at each bus in per unit (p.u., relative to the base voltage).</p>
<p><b>Lines:</b> black is the true state (from the published power flow). Red dashed is the weighted least squares estimate using all measurements, including any bad datum. Green is the estimate after the flagged measurement is removed.</p>
<p><b>How to read it:</b> good estimation means the three lines almost coincide; differences are about 0.002 p.u., so the lines overlap. A bad measurement pulls the red line away near the buses it touches, and the green line returns to the black one.</p>
</div>
<div class="chart"><canvas id="c1"></canvas></div><div class="live" id="l1"></div></div>
<div class="card"><div class="hd"><h2>Voltage error per bus</h2><button class="info" onclick="tog('h2')">ⓘ Explain</button></div>
<div class="help" id="h2">
<p><b>What it shows:</b> the absolute complex error |V estimated - V true| at each bus, which combines magnitude and angle error, in p.u.</p>
<p><b>Bars:</b> red is the raw estimate, green is after removal of the measurement flagged by the largest normalized residual test.</p>
<p><b>How to read it:</b> with no bad data the two bars match and sit at the noise floor. With bad data the red bars grow, mostly near the corrupted measurement, and the green bars fall back. This is the benefit of detection and identification. Note that errors are known only because this is a simulation.</p>
</div>
<div class="chart"><canvas id="c2"></canvas></div><div class="live" id="l2"></div></div>
<div class="card"><div class="hd"><h2>Normalized residuals</h2><button class="info" onclick="tog('h3')">ⓘ Explain</button></div>
<div class="help" id="h3">
<p><b>What it shows:</b> for each of the 52 real-valued measurements, rN = |residual| / sqrt(Omega_ii), the residual divided by its expected standard deviation. The first 26 bars are real parts (6 PMU voltages, then 20 branch currents) and the last 26 are the imaginary parts. Hover over a bar to see its name.</p>
<p><b>Threshold:</b> the dashed line at 3. With good data rN behaves like a standard normal value, so values above 3 are very unlikely. The largest bar above the line is removed first, then the estimate is recomputed.</p>
<p><b>Red bar:</b> the measurement where the error was injected. It should be the tallest. Neighbouring bars may also rise because a bad value spreads into the residuals of related measurements.</p>
<p><b>Limits:</b> critical measurements have no redundancy, so their residual is always zero and an error there is undetectable. In the default IEEE setup indices 19 and 45 behave this way; try injecting an error there.</p>
</div>
<div class="chart"><canvas id="c3"></canvas></div><div class="live" id="l3"></div></div>
<div class="card"><div class="hd"><h2>L-index and uncertainty (3 sigma)</h2><button class="info" onclick="tog('h4')">ⓘ Explain</button></div>
<div class="help" id="h4">
<p><b>What it shows:</b> the Kessel-Glavitsch L-index for each load bus. It ranges from 0 (no load) to 1 (voltage collapse). It is computed from the bus voltages and the network admittance matrix.</p>
<p><b>Blue line:</b> L from the true state. <b>Amber dashed lines:</b> L plus and minus 3 standard deviations, found by Monte Carlo: the measurement noise is redrawn repeatedly, the state is re-estimated and L recomputed.</p>
<p><b>How to read it:</b> a narrow band means estimation noise barely affects the indicator; a wide band would mean the stability assessment is unreliable. At base loading L is small and the band is tight. The research question is how this band grows as loading approaches the stability limit.</p>
</div>
<div class="chart"><canvas id="c4"></canvas></div><div class="live" id="l4"></div></div>
<div class="card"><div class="hd"><h2>Bus voltage angle</h2><button class="info" onclick="tog('h5')">ⓘ Explain</button></div>
<div class="help" id="h5">
<p><b>What it shows:</b> the voltage angle at each bus in degrees, relative to bus 1 (the reference, 0 degrees). Angle differences drive active power flow.</p>
<p><b>How to read it:</b> same colours as the magnitude plot. Estimation errors of a few hundredths of a degree are normal at these noise levels. Bad data shows up as a deviation of the red line.</p>
</div>
<div class="chart"><canvas id="c5"></canvas></div><div class="live" id="l5"></div></div>
</div></section></main>
<div class="concepts">
<h2>Concepts behind the simulation</h2>
<details><summary>What is state estimation?</summary><p>The state of a grid is the set of complex bus voltages (magnitude and angle at each bus). Operators measure only some quantities, and measurements are noisy and sometimes wrong. A state estimator combines measurements with a network model to give the most probable state. Monitoring, security assessment and control all rely on it.</p></details>
<details><summary>Why is the PMU model linear?</summary><p>A PMU measures voltage and current phasors. Because current is a linear function of voltages through the admittance matrix, the measurement model is <code>z = H x + e</code> with x the complex bus voltages. SCADA power measurements are nonlinear and need iterative solutions. Complex numbers are split into real and imaginary parts, giving 52 real measurements and 28 real states for the 14-bus case.</p></details>
<details><summary>Weighted least squares (WLS)</summary><p>The estimator minimises the weighted sum of squared residuals with weights 1/sigma squared, so accurate meters count more. The solution is <code>x = (H'WH)^-1 H'W z</code>, where <code>G = H'WH</code> is the gain matrix. Because the model is linear, one solve gives the answer.</p></details>
<details><summary>Observability</summary><p>The system is observable if the measurements determine every state, which means H has full column rank. If not, G is singular and the estimate is not unique. The app reports an error if the PMU set is not observable. In this demo all branch currents are measured, so even one PMU bus makes the system observable.</p></details>
<details><summary>Chi-square test and largest normalized residual</summary><p>The chi-square test checks if the overall fit is consistent with Gaussian noise (detection). The largest normalized residual test points to the likely culprit (identification). The measurement with the highest rN above 3 is removed and the estimate is recomputed until none remain above 3. Critical measurements cannot be checked this way.</p></details>
<details><summary>L-index and uncertainty</summary><p>The L-index of a load bus is <code>|1 - sum(F_ji V_i) / V_j|</code> over generator buses i, with <code>F = -Y_LL^-1 Y_LG</code>. Because it depends on the estimated voltages, estimation noise propagates into it. The app measures that spread by Monte Carlo, and it can also be approximated analytically from the estimator covariance <code>(H'WH)^-1</code>.</p></details>
<details><summary>Experiments to try</summary><ul>
<li>Untick "Inject bad data": no alarm, and the red and green curves coincide.</li>
<li>Set the error size to 0.05, then 0.02: small errors may no longer be detected, showing the detection limit.</li>
<li>Raise the voltage and current noise: errors and the L-index band grow.</li>
<li>Inject an error at index 19 or 45 (critical measurements in the default setup): the chi-square statistic does not rise, yet the estimate is wrong.</li>
<li>Switch PMU placement to sparse: fewer measurements, so the redundancy and the residual checks weaken.</li>
</ul></details>
<details><summary>Limitations</summary><p>Only PMU measurements, independent Gaussian noise, a single injected error, and a true state taken from a published solution with rounded values. IEEE data was typed from published values and should be verified against pandapower or MATPOWER.</p></details>
</div>
<script>
const $=id=>document.getElementById(id);
const charts={};
function mk(id,cfg){if(charts[id])charts[id].destroy();cfg.options=Object.assign({responsive:true,maintainAspectRatio:false,animation:false},cfg.options||{});charts[id]=new Chart($(id),cfg);}
function tog(id){$(id).classList.toggle("open");}
let allOpen=false;
function toggleAll(){allOpen=!allOpen;document.querySelectorAll(".help").forEach(e=>e.classList.toggle("open",allOpen));document.querySelector(".hbtn").textContent=allOpen?"Hide explanations":"Explain all graphs";}
[["sv","svv"],["si","siv"],["bs","bsv"]].forEach(p=>$(p[0]).oninput=()=>$(p[1]).textContent=$(p[0]).value);
function kpi(t,v,cls){return '<div class="kpi"><small>'+t+'</small><b class="'+(cls||'')+'">'+v+'</b></div>';}
function argmax(a){let k=0;for(let i=1;i<a.length;i++)if(a[i]>a[k])k=i;return k;}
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
 const sd=li.std||li.true.map(()=>0);
 const hi=li.true.map((x,i)=>x+3*sd[i]), lo=li.true.map((x,i)=>x-3*sd[i]);
 mk("c4",{type:"line",data:{labels:lb,datasets:[
  {label:"L-index (true)",data:li.true,borderColor:"#2f6fed",pointRadius:3,tension:0},
  {label:"+3 sigma",data:hi,borderColor:"#d98e04",borderDash:[4,4],pointRadius:0,tension:0},
  {label:"-3 sigma",data:lo,borderColor:"#d98e04",borderDash:[4,4],pointRadius:0,tension:0}]},
  options:{scales:{x:{title:{display:true,text:"Load bus"}},y:{title:{display:true,text:"L"}}}}});
 drawNet(d);
 live(d,nr,inj,li,lb,sd);
}
function live(d,nr,inj,li,lb,sd){
 const v=d.voltages;
 const dm=v.raw_mag.map((x,i)=>Math.abs(x-v.true_mag[i])), dmc=v.clean_mag.map((x,i)=>Math.abs(x-v.true_mag[i]));
 const da=v.raw_ang.map((x,i)=>Math.abs(x-v.true_ang[i])), dac=v.clean_ang.map((x,i)=>Math.abs(x-v.true_ang[i]));
 const er=d.error_by_bus.raw, ec=d.error_by_bus.clean;
 const a=argmax(dm), b=argmax(da), c=argmax(er), e=argmax(ec);
 $("l1").textContent="This run: largest magnitude gap raw "+dm[a].toFixed(5)+" p.u. at bus "+(a+1)+"; after LNR "+Math.max(...dmc).toFixed(5)+" p.u.";
 $("l5").textContent="This run: largest angle gap raw "+da[b].toFixed(3)+" deg at bus "+(b+1)+"; after LNR "+Math.max(...dac).toFixed(3)+" deg.";
 $("l2").textContent="This run: raw error peaks at bus "+(c+1)+" ("+er[c].toFixed(4)+" p.u.); after LNR the peak is bus "+(e+1)+" ("+ec[e].toFixed(4)+" p.u.).";
 const k=argmax(nr), over=nr.filter(x=>x>3).length;
 let t="This run: largest rN is "+nr[k].toFixed(1)+" at "+d.labels[k]+"; "+over+" measurement(s) above 3.";
 if(inj!==undefined)t+=" Injected "+d.labels[inj]+" has rN "+nr[inj].toFixed(1)+(nr[inj]>3?" (flagged).":" (not flagged).");
 $("l3").textContent=t;
 const j=argmax(li.true), w=argmax(sd);
 $("l4").textContent="This run: highest L is "+li.true[j].toFixed(3)+" at bus "+lb[j]+"; widest 3-sigma band is "+(3*sd[w]).toFixed(4)+" at bus "+lb[w]+".";
 $("l0").textContent="This run: PMU buses "+d.pmu_buses.map(x=>x+1).join(", ")+"; generator buses "+d.gen_buses.map(x=>x+1).join(", ")+".";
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

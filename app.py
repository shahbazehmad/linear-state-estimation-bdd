from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from typing import Optional
from lse.service import run

app = FastAPI(title="Linear state estimation demo")

PAGE = """<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Linear State Estimation Demo</title>
<style>body{font-family:system-ui,sans-serif;max-width:760px;margin:2rem auto;padding:0 1rem}label{display:block;margin:.6rem 0}
pre{background:#f4f4f4;padding:1rem;overflow:auto}button{padding:.5rem 1rem}</style></head><body>
<h1>Linear PMU state estimation</h1>
<p>WLS estimation, chi-square and largest normalized residual bad data handling, L-index uncertainty.</p>
<label>Test system <select id="cs"><option value="ieee14">IEEE 14-bus</option><option value="synthetic14">Synthetic 14-bus</option></select></label>
<label>PMU placement <select id="pmu"><option value="full">full (6 buses)</option><option value="medium">medium (3 buses)</option><option value="sparse">sparse (1 bus)</option></select></label>
<label>Voltage noise sigma (p.u.) <input id="sv" value="0.002"></label>
<label>Current noise sigma (p.u.) <input id="si" value="0.004"></label>
<label><input type="checkbox" id="bad" checked> Inject bad data (+0.15) at measurement index <input id="bi" value="9" size="3"></label>
<button onclick="go()">Run</button><pre id="out">Press Run.</pre>
<script>async function go(){const q=new URLSearchParams({case:cs.value,pmu_set:pmu.value,sigma_v:sv.value,sigma_i:si.value,mc_runs:100});
if(bad.checked)q.set("bad_index",bi.value);out.textContent="Running...";
const r=await fetch("/api/run?"+q);out.textContent=JSON.stringify(await r.json(),null,2)}</script></body></html>"""

@app.get("/", response_class=HTMLResponse)
def home():
    return PAGE

@app.get("/api/run")
def api_run(case: str = "ieee14", pmu_set: str = "full", sigma_v: float = 0.002, sigma_i: float = 0.004,
            bad_index: Optional[int] = None, mc_runs: int = 100):
    return run(pmu_set, sigma_v, sigma_i, bad_index, 0.15, mc_runs, case=case)

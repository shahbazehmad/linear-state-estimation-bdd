# Linear PMU-based state estimation: bad data detection and L-index uncertainty

Small, self-contained Python study for power system state estimation research.

## Contents
- `lse/estimator.py` - linear WLS estimator in rectangular coordinates (PMU voltage and branch current phasors), gain matrix, rank-based observability check.
- `lse/bad_data.py` - chi-square test and iterative largest normalized residual (LNR) identification.
- `lse/stability.py` - L-index voltage stability indicator.
- `examples/run_demo.py` - end-to-end demo, including Monte Carlo propagation of measurement noise into the L-index.
- `tests/` - pytest checks.

## Run
```
pip install -r requirements.txt
python -m examples.run_demo
pytest
```

## Notes
The 14-bus network uses synthetic illustrative parameters, not the IEEE 14-bus data. Planned next steps: SCADA/hybrid WLS, topological observability, leverage points, PV-curve based indicators, pandapower/IEEE benchmark systems.

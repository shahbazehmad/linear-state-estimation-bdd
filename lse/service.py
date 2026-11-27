"""Pure-Python service layer used by the web demo."""
import numpy as np
from .network import make_test_network, build_ybus, true_state, bus_shunts, gen_buses
from .estimator import build_model, to_real, stack, unstack, wls, observable
from .bad_data import chi_square_test, lnr_identify
from .stability import l_index

PRESETS = {"sparse": [0], "medium": [0, 5, 8], "full": [0, 1, 3, 5, 8, 11]}

def run(pmu_set="full", sigma_v=0.002, sigma_i=0.004, bad_index=None, bad_size=0.15,
        mc_runs=100, seed=1, case="synthetic14"):
    case = case if case in ("synthetic14", "ieee14") else "synthetic14"
    sigma_v = min(max(float(sigma_v), 1e-4), 0.05)
    sigma_i = min(max(float(sigma_i), 1e-4), 0.05)
    mc_runs = int(min(max(int(mc_runs), 0), 300))
    n, br = make_test_network(case)
    Y = build_ybus(n, br, bus_shunts(case)); V = true_state(n, case=case)
    rng = np.random.default_rng(seed)
    v_buses = PRESETS.get(pmu_set, PRESETS["full"])
    i_br = list(range(len(br)))
    Hc = build_model(n, br, v_buses, i_br); H = to_real(Hc)
    out = {"case": case, "n_bus": n, "n_meas": int(H.shape[0]), "n_states": int(H.shape[1]), "pmu_buses": v_buses}
    obs = bool(observable(H)); out["observable"] = obs
    if not obs:
        out["message"] = "Not observable with this PMU set: add PMU voltage measurements."
        return out
    sigma = np.concatenate([[sigma_v]*len(v_buses)+[sigma_i]*len(i_br)]*2)
    zc = Hc @ V
    z = stack(zc) + sigma*rng.standard_normal(len(sigma))
    if bad_index is not None:
        k = int(bad_index) % len(z); z[k] += float(bad_size); out["injected_index"] = k
    x, r, G, om = wls(H, z, sigma)
    det, J, thr = chi_square_test(H, z, sigma)
    out.update({"chi2_detected": bool(det), "chi2_J": J, "chi2_threshold": float(thr),
                "max_voltage_error_pu": float(np.abs(unstack(x)-V).max())})
    xc, removed = lnr_identify(H, z, sigma)
    out["lnr_removed"] = [int(i) for i in removed]
    out["max_voltage_error_after_pu"] = float(np.abs(unstack(xc)-V).max())
    gens = gen_buses(case)
    load, Lt = l_index(Y, V, gens)
    Ls = []
    for _ in range(mc_runs):
        zz = stack(zc) + sigma*rng.standard_normal(len(sigma))
        xe = wls(H, zz, sigma)[0]
        Ls.append(l_index(Y, unstack(xe), gens)[1])
    out["l_index"] = {"buses": [int(b) for b in load], "true": [float(v) for v in Lt]}
    if Ls:
        Ls = np.array(Ls); out["l_index"]["std"] = [float(v) for v in Ls.std(axis=0)]
    return out

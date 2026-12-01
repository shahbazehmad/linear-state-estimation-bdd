"""Pure-Python service layer used by the web demo."""
import numpy as np
from .network import make_test_network, build_ybus, true_state, bus_shunts, gen_buses
from .estimator import build_model, to_real, stack, unstack, wls, observable
from .bad_data import chi_square_test, lnr_identify
from .stability import l_index

PRESETS = {"sparse": [0], "medium": [0, 5, 8], "full": [0, 1, 3, 5, 8, 11]}

def _polar(V):
    return [round(float(v), 5) for v in np.abs(V)], [round(float(v), 3) for v in np.rad2deg(np.angle(V))]

def run(pmu_set="full", sigma_v=0.002, sigma_i=0.004, bad_index=None, bad_size=0.15,
        mc_runs=100, seed=1, case="synthetic14"):
    case = case if case in ("synthetic14", "ieee14") else "synthetic14"
    sigma_v = min(max(float(sigma_v), 1e-4), 0.05)
    sigma_i = min(max(float(sigma_i), 1e-4), 0.05)
    bad_size = min(max(float(bad_size), -0.5), 0.5)
    mc_runs = int(min(max(int(mc_runs), 0), 300))
    n, br = make_test_network(case)
    Y = build_ybus(n, br, bus_shunts(case)); V = true_state(n, case=case)
    rng = np.random.default_rng(seed)
    v_buses = PRESETS.get(pmu_set, PRESETS["full"])
    i_br = list(range(len(br)))
    Hc = build_model(n, br, v_buses, i_br); H = to_real(Hc)
    gens = gen_buses(case)
    names = [f"V{b+1}" for b in v_buses] + [f"I{br[k][0]+1}-{br[k][1]+1}" for k in i_br]
    labels = [s + " Re" for s in names] + [s + " Im" for s in names]
    out = {"case": case, "n_bus": n, "n_meas": int(H.shape[0]), "n_states": int(H.shape[1]),
           "pmu_buses": v_buses, "gen_buses": gens,
           "branches": [[int(b[0]), int(b[1])] for b in br], "labels": labels}
    obs = bool(observable(H)); out["observable"] = obs
    if not obs:
        out["message"] = "Not observable with this PMU set: add PMU voltage measurements."
        return out
    sigma = np.concatenate([[sigma_v]*len(v_buses)+[sigma_i]*len(i_br)]*2)
    zc = Hc @ V
    z = stack(zc) + sigma*rng.standard_normal(len(sigma))
    if bad_index is not None:
        k = int(bad_index) % len(z); z[k] += bad_size; out["injected_index"] = k
    x, r, G, om = wls(H, z, sigma)
    det, J, thr = chi_square_test(H, z, sigma)
    with np.errstate(divide="ignore", invalid="ignore"):
        rn = np.abs(r)/np.sqrt(np.where(om > 1e-12, om, np.nan))
    rn = np.nan_to_num(rn, nan=0.0)
    xc, removed = lnr_identify(H, z, sigma)
    Vr, Vc = unstack(x), unstack(xc)
    out.update({"chi2_detected": bool(det), "chi2_J": J, "chi2_threshold": float(thr),
                "max_voltage_error_pu": float(np.abs(Vr-V).max()),
                "lnr_removed": [int(i) for i in removed],
                "max_voltage_error_after_pu": float(np.abs(Vc-V).max()),
                "norm_residuals": [round(float(v), 3) for v in rn]})
    tm, ta = _polar(V); rm, ra = _polar(Vr); cm, ca = _polar(Vc)
    out["voltages"] = {"true_mag": tm, "true_ang": ta, "raw_mag": rm, "raw_ang": ra, "clean_mag": cm, "clean_ang": ca}
    out["error_by_bus"] = {"raw": [float(v) for v in np.abs(Vr-V)], "clean": [float(v) for v in np.abs(Vc-V)]}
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

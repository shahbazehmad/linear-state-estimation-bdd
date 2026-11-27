import numpy as np
from lse.network import make_test_network, build_ybus, true_state, bus_shunts
from lse.service import run

def test_ieee14_ybus_symmetric_and_sized():
    n, br = make_test_network("ieee14")
    Y = build_ybus(n, br, bus_shunts("ieee14"))
    assert Y.shape == (14, 14) and len(br) == 20
    assert np.allclose(Y, Y.T)

def test_ieee14_kcl_residual_small():
    n, br = make_test_network("ieee14")
    Y = build_ybus(n, br, bus_shunts("ieee14")); V = true_state(n, case="ieee14")
    S = V*np.conj(Y @ V)*100
    assert abs(S.real.sum() - 13.4) < 1.0

def test_ieee14_service_detects_bad_data():
    out = run(case="ieee14", bad_index=9)
    assert out["observable"] and out["chi2_detected"] and 9 in out["lnr_removed"]

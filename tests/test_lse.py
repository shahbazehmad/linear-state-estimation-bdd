import numpy as np
from lse import *
from lse.estimator import to_real, stack, unstack
from lse.network import true_state

def setup():
    n, br = make_test_network(); V = true_state(n)
    Hc = build_model(n, br, [0,1,3,5,8,11], list(range(len(br)))); H = to_real(Hc)
    sigma = np.full(H.shape[0], 0.003)
    return n, br, V, Hc, H, sigma

def test_noise_free_exact():
    n, br, V, Hc, H, s = setup()
    x, *_ = wls(H, stack(Hc @ V), s)
    assert np.allclose(unstack(x), V, atol=1e-9)

def test_bad_data_identified():
    n, br, V, Hc, H, s = setup()
    z = stack(Hc @ V) + s*np.random.default_rng(3).standard_normal(len(s)); z[10] += 0.2
    assert chi_square_test(H, z, s)[0]
    _, removed = lnr_identify(H, z, s)
    assert 10 in removed

def test_observability():
    n, br, *_ = setup()
    assert not observable(to_real(build_model(n, br, [0], [0])))

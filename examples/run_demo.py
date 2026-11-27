"""Demo: linear SE, bad data detection, observability, and L-index uncertainty."""
import numpy as np
from lse import *
from lse.estimator import to_real, stack, unstack
from lse.network import true_state

n, br = make_test_network()
Y = build_ybus(n, br)
V = true_state(n)
rng = np.random.default_rng(1)

v_buses = [0, 1, 3, 5, 8, 11]
i_br = list(range(len(br)))
Hc = build_model(n, br, v_buses, i_br)
H = to_real(Hc)
print("Observable:", observable(H), "| measurements:", H.shape[0], "| states:", H.shape[1])

sig_v, sig_i = 0.002, 0.004
sigma = np.concatenate([[sig_v]*len(v_buses)+[sig_i]*len(i_br)]*2)
zc = Hc @ V
z = stack(zc) + sigma*rng.standard_normal(len(sigma))

x, r, G, om = wls(H, z, sigma)
print("Max voltage error (p.u.):", np.abs(unstack(x)-V).max())
print("Chi-square on clean data (detected, J, thr):", chi_square_test(H, z, sigma))

zbad = z.copy(); k = len(v_buses)+3
zbad[k] += 0.15
print("Chi-square with bad data:", chi_square_test(H, zbad, sigma))
xc, removed = lnr_identify(H, zbad, sigma)
print("LNR removed measurement indices:", removed, "(injected at", k, ")")
print("Max voltage error after removal:", np.abs(unstack(xc)-V).max())

gens = [0, 1, 2]
load, L_true = l_index(Y, V, gens)
Ls = []
for _ in range(200):
    zz = stack(zc) + sigma*rng.standard_normal(len(sigma))
    xe, *_ = wls(H, zz, sigma)
    Ls.append(l_index(Y, unstack(xe), gens)[1])
Ls = np.array(Ls)
print("L-index std over load buses (max):", Ls.std(axis=0).max())

Hc2 = build_model(n, br, [0], [0, 1, 2]); print("Sparse PMU set observable:", observable(to_real(Hc2)))

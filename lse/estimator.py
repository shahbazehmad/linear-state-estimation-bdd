"""Linear PMU-based WLS state estimation in rectangular coordinates."""
import numpy as np
from .network import split

def build_model(n, branches, v_buses, i_branches):
    """Complex H for z = H V. Rows: PMU voltages at v_buses, from-end currents on i_branches (tap-aware)."""
    rows = []
    for b in v_buses:
        r = np.zeros(n, complex); r[b] = 1; rows.append(r)
    for k in i_branches:
        f, t, rr, x, bb, a = split(branches[k])
        y = 1/(rr+1j*x); ysh = 1j*bb/2
        r = np.zeros(n, complex); r[f] = (y+ysh)/a**2; r[t] = -y/a; rows.append(r)
    return np.array(rows)

def to_real(Hc):
    """Map complex model to real [Re;Im] stacking: x=[Re V; Im V]."""
    A, B = Hc.real, Hc.imag
    return np.block([[A, -B], [B, A]])

def stack(zc):
    return np.concatenate([zc.real, zc.imag])

def unstack(x):
    n = len(x)//2
    return x[:n] + 1j*x[n:]

def observable(H):
    return np.linalg.matrix_rank(H) == H.shape[1]

def wls(H, z, sigma):
    """Returns x_hat, residual r, gain G, and residual covariance diag Omega."""
    W = np.diag(1/np.asarray(sigma)**2)
    G = H.T @ W @ H
    Ginv = np.linalg.inv(G)
    x = Ginv @ H.T @ W @ z
    r = z - H @ x
    Omega = np.diag(np.diag(np.linalg.inv(W)) - np.diag(H @ Ginv @ H.T))
    return x, r, G, np.diag(Omega)

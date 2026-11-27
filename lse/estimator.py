"""Linear PMU-based WLS state estimation in rectangular coordinates."""
import numpy as np

def _branch_y(branches, k):
    f, t, r, x, b = branches[k]
    y = 1/(r+1j*x)
    return f, t, y, 1j*b/2

def build_model(n, branches, v_buses, i_branches):
    """Complex H for z = H V. Rows: PMU voltages at v_buses, from-end currents on i_branches."""
    rows = []
    for b in v_buses:
        r = np.zeros(n, complex); r[b] = 1; rows.append(r)
    for k in i_branches:
        f, t, y, ysh = _branch_y(branches, k)
        r = np.zeros(n, complex); r[f] = y+ysh; r[t] = -y; rows.append(r)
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

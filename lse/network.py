"""Synthetic 14-bus test network (illustrative parameters, NOT the IEEE 14-bus data)."""
import numpy as np

BRANCHES = [  # from, to, r, x, b_total (p.u.)
    (0,1,0.02,0.06,0.03),(0,4,0.05,0.19,0.02),(1,2,0.05,0.17,0.02),(1,3,0.06,0.17,0.02),
    (1,4,0.05,0.20,0.02),(2,3,0.07,0.17,0.00),(3,4,0.01,0.04,0.00),(3,6,0.00,0.21,0.00),
    (3,8,0.00,0.56,0.00),(4,5,0.00,0.25,0.00),(5,10,0.09,0.20,0.00),(5,11,0.12,0.26,0.00),
    (5,12,0.07,0.13,0.00),(6,7,0.00,0.18,0.00),(6,8,0.00,0.11,0.00),(8,9,0.03,0.08,0.00),
    (8,13,0.13,0.27,0.00),(9,10,0.08,0.19,0.00),(11,12,0.22,0.20,0.00),(12,13,0.17,0.35,0.00)]
N = 14

def make_test_network():
    return N, list(BRANCHES)

def build_ybus(n, branches):
    Y = np.zeros((n, n), complex)
    for f, t, r, x, b in branches:
        y = 1/(r+1j*x); Y[f,f] += y+1j*b/2; Y[t,t] += y+1j*b/2; Y[f,t] -= y; Y[t,f] -= y
    return Y

def true_state(n, seed=0):
    rng = np.random.default_rng(seed)
    mag = 1.0 + 0.02*rng.standard_normal(n) - 0.04*np.linspace(0,1,n)
    ang = -np.deg2rad(np.linspace(0, 12, n)) + np.deg2rad(0.3*rng.standard_normal(n))
    return mag*np.exp(1j*ang)

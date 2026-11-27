"""Test networks. Branch tuple: (from, to, r, x, b_total[, tap]) in p.u., 0-indexed buses.

- "synthetic14": illustrative parameters, NOT the IEEE data.
- "ieee14": IEEE 14-bus branch/shunt data as commonly published (MATPOWER case14 layout).
  True state = rounded published power-flow solution (check against pandapower/MATPOWER case14).
"""
import numpy as np

SYN_BRANCHES = [
    (0,1,0.02,0.06,0.03),(0,4,0.05,0.19,0.02),(1,2,0.05,0.17,0.02),(1,3,0.06,0.17,0.02),
    (1,4,0.05,0.20,0.02),(2,3,0.07,0.17,0.00),(3,4,0.01,0.04,0.00),(3,6,0.00,0.21,0.00),
    (3,8,0.00,0.56,0.00),(4,5,0.00,0.25,0.00),(5,10,0.09,0.20,0.00),(5,11,0.12,0.26,0.00),
    (5,12,0.07,0.13,0.00),(6,7,0.00,0.18,0.00),(6,8,0.00,0.11,0.00),(8,9,0.03,0.08,0.00),
    (8,13,0.13,0.27,0.00),(9,10,0.08,0.19,0.00),(11,12,0.22,0.20,0.00),(12,13,0.17,0.35,0.00)]
N = 14

IEEE14_BRANCHES = [
    (0,1,0.01938,0.05917,0.0528),(0,4,0.05403,0.22304,0.0492),(1,2,0.04699,0.19797,0.0438),
    (1,3,0.05811,0.17632,0.0374),(1,4,0.05695,0.17388,0.0340),(2,3,0.06701,0.17103,0.0346),
    (3,4,0.01335,0.04211,0.0128),(3,6,0.0,0.20912,0.0,0.978),(3,8,0.0,0.55618,0.0,0.969),
    (4,5,0.0,0.25202,0.0,0.932),(5,10,0.09498,0.19890,0.0),(5,11,0.12291,0.25581,0.0),
    (5,12,0.06615,0.13027,0.0),(6,7,0.0,0.17615,0.0),(6,8,0.0,0.11001,0.0),
    (8,9,0.03181,0.08450,0.0),(8,13,0.12711,0.27038,0.0),(9,10,0.08205,0.19207,0.0),
    (11,12,0.22092,0.19988,0.0),(12,13,0.17093,0.34802,0.0)]
IEEE14_SHUNT = {8: 0.19j}
IEEE14_VM = [1.060,1.045,1.010,1.019,1.020,1.070,1.062,1.090,1.056,1.051,1.057,1.055,1.050,1.036]
IEEE14_VA = [0.0,-4.98,-12.72,-10.33,-8.78,-14.22,-13.37,-13.36,-14.94,-15.10,-14.79,-15.07,-15.16,-16.04]
IEEE14_GENS = [0,1,2,5,7]

def make_test_network(case="synthetic14"):
    return N, list(IEEE14_BRANCHES if case == "ieee14" else SYN_BRANCHES)

def bus_shunts(case="synthetic14"):
    return dict(IEEE14_SHUNT) if case == "ieee14" else {}

def gen_buses(case="synthetic14"):
    return list(IEEE14_GENS) if case == "ieee14" else [0, 1, 2]

def split(br):
    f, t, r, x, b = br[:5]
    return f, t, r, x, b, (br[5] if len(br) > 5 else 1.0)

def build_ybus(n, branches, shunts=None):
    Y = np.zeros((n, n), complex)
    for br in branches:
        f, t, r, x, b, a = split(br)
        y = 1/(r+1j*x)
        Y[f,f] += (y+1j*b/2)/a**2; Y[t,t] += y+1j*b/2
        Y[f,t] -= y/a; Y[t,f] -= y/a
    for k, v in (shunts or {}).items():
        Y[k,k] += v
    return Y

def true_state(n, seed=0, case="synthetic14"):
    if case == "ieee14":
        return np.array(IEEE14_VM)*np.exp(1j*np.deg2rad(IEEE14_VA))
    rng = np.random.default_rng(seed)
    mag = 1.0 + 0.02*rng.standard_normal(n) - 0.04*np.linspace(0,1,n)
    ang = -np.deg2rad(np.linspace(0, 12, n)) + np.deg2rad(0.3*rng.standard_normal(n))
    return mag*np.exp(1j*ang)

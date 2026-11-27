"""Voltage stability indicator: Kessel-Glavitsch L-index (assumes load buses are given)."""
import numpy as np

def l_index(Y, V, gen_buses):
    n = len(V); load = [i for i in range(n) if i not in gen_buses]
    Yll = Y[np.ix_(load, load)]; Ylg = Y[np.ix_(load, gen_buses)]
    F = -np.linalg.solve(Yll, Ylg)
    L = np.abs(1 - (F @ V[gen_buses])/V[load])
    return load, L

"""Bad data detection and identification."""
import numpy as np
from scipy.stats import chi2
from .estimator import wls

def chi_square_test(H, z, sigma, alpha=0.01):
    x, r, G, om = wls(H, z, sigma)
    J = float(np.sum((r/np.asarray(sigma))**2))
    dof = H.shape[0]-H.shape[1]
    thr = chi2.ppf(1-alpha, dof)
    return J > thr, J, thr

def lnr_identify(H, z, sigma, thresh=3.0, max_iter=10):
    """Iteratively remove the largest-normalized-residual measurement. Returns x, removed indices."""
    keep = list(range(H.shape[0])); removed = []
    sigma = np.asarray(sigma)
    for _ in range(max_iter):
        x, r, G, om = wls(H[keep], z[keep], sigma[keep])
        with np.errstate(divide="ignore", invalid="ignore"):
            rn = np.abs(r)/np.sqrt(np.where(om > 1e-12, om, np.nan))
        rn = np.nan_to_num(rn, nan=0.0)
        i = int(np.argmax(rn))
        if rn[i] <= thresh: break
        removed.append(keep.pop(i))
    return x, removed

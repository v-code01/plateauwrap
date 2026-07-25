"""The consequence, shown through the real PyEMD extrema finder and full decomposition.

On the default extrema_detection='simple' path the real _find_extrema_simple drops an interior flat
extremum at samples 1 and 2 and injects a spurious extremum at a left-boundary plateau, classified from
the wrap-around last difference. Perturbing the tied first sample by 1e-9 removes the spurious extremum,
and the two 1e-9-apart signals decompose into IMFs that differ by an order-one amount, a discontinuity in
the decomposition. Reconstruction stays exact, so the fault is in the IMF content, not the sum. This
module drives the real class so every extremum is PyEMD's own output.
"""
from __future__ import annotations

import numpy as np
from PyEMD import EMD

from extrema import correct_extrema

_emd = EMD()   # default extrema_detection='simple'


def _maxima(S):
    S = np.asarray(S, dtype=float)
    T = np.arange(len(S), dtype=float)
    mx_pos, _, _, _, _ = _emd._find_extrema_simple(T, S)
    return sorted(int(i) for i in mx_pos)


def interior_plateau_dropped():
    """An interior flat peak at samples 1 and 2 is missing from the real maxima; shifted, it is found."""
    s = [-1.0, 1, 1, -2, 3, -1, 2, -3]
    s_shifted = [-1.0, 0, 1, 1, -2, 3, -1, 2, -3]        # same peak at samples 2 and 3, midpoint 2
    return {"pyemd": _maxima(s), "correct": correct_extrema(s)[0], "dropped_index": 2,
            "peak_missing": 2 not in _maxima(s),
            "shifted_pyemd": _maxima(s_shifted), "shifted_found": 2 in _maxima(s_shifted)}


def boundary_plateau_spurious():
    """A left-boundary plateau injects a spurious maximum at index 0 from the wrap-around last diff."""
    s = [3.0, 3, 0, 4, -1, 3, -2, 2, -3, 1, -1, 0, 2]
    s_pert = list(s)
    s_pert[0] += 1e-9                                     # break the tie
    return {"last_diff": float(np.diff(s)[-1]), "pyemd": _maxima(s), "correct": correct_extrema(s)[0],
            "spurious_at_zero": 0 in _maxima(s), "perturbed": _maxima(s_pert),
            "spurious_gone_after_perturb": 0 not in _maxima(s_pert)}


def emd_diverges_from_tiny_perturbation():
    """The two 1e-9-apart signals decompose into IMFs differing by an order-one amount."""
    s = np.array([3.0, 3, 0, 4, -1, 3, -2, 2, -3, 1, -1, 0, 2])
    s_pert = s.copy()
    s_pert[0] += 1e-9
    imf1 = EMD().emd(s)
    imf2 = EMD().emd(s_pert)
    k = min(imf1.shape[0], imf2.shape[0])
    max_imf_diff = float(np.max(np.abs(imf1[:k] - imf2[:k])))
    recon = float(np.max(np.abs(imf1.sum(0) - s)))
    return {"max_imf_diff": max_imf_diff, "reconstruction_error": recon,
            "diverges": max_imf_diff > 0.1, "reconstruction_exact": recon < 1e-9}


if __name__ == "__main__":
    d = interior_plateau_dropped()
    print(f"interior plateau: PyEMD maxima {d['pyemd']} vs correct {d['correct']}; peak at 2 missing={d['peak_missing']}")
    print(f"  shifted to [2,3]: PyEMD maxima {d['shifted_pyemd']}, found={d['shifted_found']}")
    b = boundary_plateau_spurious()
    print(f"\nleft-boundary plateau (last diff {b['last_diff']}): PyEMD maxima {b['pyemd']} vs correct {b['correct']}")
    print(f"  spurious max at 0={b['spurious_at_zero']}; after 1e-9 perturb {b['perturbed']}, gone={b['spurious_gone_after_perturb']}")
    e = emd_diverges_from_tiny_perturbation()
    print(f"\nfull EMD on 1e-9-apart inputs: max|IMF diff| {e['max_imf_diff']:.4f} (diverges={e['diverges']}), "
          f"reconstruction error {e['reconstruction_error']:.2e} (exact={e['reconstruction_exact']})")

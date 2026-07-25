"""The plateau extrema logic with the boundary guard buggy or correct, modelled without PyEMD.

The simple extrema finder adds flat plateaus to the strict local maxima and minima. A plateau is a
maximum when the difference rises into it and falls out of it, read as `d_before = d[debs - 1]` and
`d_after = d[fins]`, where `debs` and `fins` index the difference array. The left-boundary plateau has
`debs[0] == 0`, so `d[debs - 1]` is `d[-1]`, the last difference, which is unrelated to the boundary and
must be excluded; the interior plateau at samples 1 and 2 has `debs[0] == 1` and a valid `d_before` of
`d[0]`. This module runs the identical plateau logic with the left guard testing `debs[0] == 1` (as PyEMD
does) or `debs[0] == 0` (correct), so the only difference is which plateau is dropped.
"""
from __future__ import annotations

import numpy as np


def find_extrema(S, left_guard_value):
    """Local maxima and minima with plateaus; left_guard_value is the debs[0] value that is dropped."""
    S = np.asarray(S, dtype=float)
    d = np.diff(S)
    d1, d2 = d[:-1], d[1:]
    sign_change = d1 * d2 < 0
    indmin = list(np.nonzero(sign_change & (d1 < 0))[0] + 1)
    indmax = list(np.nonzero(sign_change & (d1 > 0))[0] + 1)
    if np.any(d == 0):
        bad = d == 0
        dd = np.diff(np.concatenate(([0], bad, [0])))
        debs = np.nonzero(dd == 1)[0]
        fins = np.nonzero(dd == -1)[0]
        if len(debs) > 0 and debs[0] == left_guard_value:      # PyEMD: 1; correct: 0
            debs, fins = (debs[1:], fins[1:]) if len(debs) > 1 else (np.array([], int), np.array([], int))
        if len(debs) > 0 and fins[-1] == len(S) - 1:
            debs, fins = (debs[:-1], fins[:-1]) if len(debs) > 1 else (np.array([], int), np.array([], int))
        if len(debs) > 0:
            d_before = d[debs - 1]
            d_after = d[fins]
            mid = np.round((fins + debs) / 2.0).astype(int)
            indmax = sorted(indmax + list(mid[(d_before > 0) & (d_after < 0)]))
            indmin = sorted(indmin + list(mid[(d_before < 0) & (d_after > 0)]))
    return sorted(int(i) for i in indmax), sorted(int(i) for i in indmin)


def pyemd_extrema(S):
    """The PyEMD guard: drops the plateau with debs[0] == 1."""
    return find_extrema(S, left_guard_value=1)


def correct_extrema(S):
    """The correct guard: drops the left-boundary plateau with debs[0] == 0."""
    return find_extrema(S, left_guard_value=0)


if __name__ == "__main__":
    s1 = [-1.0, 1, 1, -2, 3, -1, 2, -3]        # interior flat peak at samples 1, 2
    s2 = [3.0, 3, 0, 4, -1, 3, -2, 2, -3, 1, -1, 0, 2]   # left-boundary plateau, last diff +2
    print(f"interior peak [1,2]: PyEMD maxima {pyemd_extrema(s1)[0]}, correct {correct_extrema(s1)[0]}")
    print(f"left-boundary plateau: PyEMD maxima {pyemd_extrema(s2)[0]}, correct {correct_extrema(s2)[0]}")

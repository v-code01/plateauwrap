"""The plateau guard that drops the wrong boundary, so it wraps around for the slope before a flat onset.

The simple extrema finder augments the strict local maxima and minima with flat plateaus, a plateau being
a max when the slope rises into it and falls out of it. The slopes are read from the difference array d as
`d_before = d[debs - 1]` and `d_after = d[fins]`, where `debs` and `fins` index d. A plateau at the left
boundary has `debs[0] == 0`, so `d[debs - 1]` is `d[-1]`, the signal's last difference, wrapping around to
a slope that has nothing to do with the boundary; that plateau must be dropped. The guard instead drops
the plateau with `debs[0] == 1`, which is a genuine interior plateau at samples 1 and 2 whose `d_before`
is the well-defined `d[0]`. So an interior flat extremum is silently dropped, while a left-boundary
plateau is kept and classified from the wrap-around last difference. The symmetric right guard uses
`fins[-1] == len(S) - 1`, which is the boundary index, showing the left guard should test `debs[0] == 0`.
"""
from __future__ import annotations

# PyEMD/EMD.py, _find_extrema_simple, EMD-signal 1.10.0 and current main (identical), lines 642-669:
#
#     bad = d == 0
#     dd = np.diff(np.concatenate(([0], bad, [0])))
#     debs = np.nonzero(dd == 1)[0]        # plateau starts, indexing d
#     fins = np.nonzero(dd == -1)[0]       # plateau ends,   indexing d
#
#     if len(debs) > 0 and debs[0] == 1:              # <- drops an interior plateau (samples 1,2)
#         ...drop the first plateau...
#     if len(debs) > 0 and fins[-1] == len(S) - 1:    # <- right guard tests the boundary index
#         ...drop the last plateau...
#     if len(debs) > 0:
#         d_before = d[debs - 1]           # debs[0]==0 makes this d[-1], the last diff (wrap-around)
#         d_after = d[fins]
LEFT_GUARD_TESTS_DEBS0_EQUALS_ONE = True                 # should be == 0
RIGHT_GUARD_TESTS_FINS_LAST_EQUALS_LEN_S_MINUS_1 = True  # the correct boundary index, by symmetry
D_BEFORE_IS_D_DEBS_MINUS_1_WRAPS_TO_LAST_DIFF_AT_DEBS0_ZERO = True

# Consequences on the default extrema_detection='simple' path: an interior plateau at samples 1 and 2 is
# dropped (a missed extremum), and a left-boundary plateau S[0]==S[1] is kept and classified from the
# wrap-around last difference (a spurious or misclassified extremum).
INTERIOR_PLATEAU_AT_SAMPLES_1_2_IS_DROPPED = True
LEFT_BOUNDARY_PLATEAU_CLASSIFIED_FROM_WRAPAROUND_LAST_DIFF = True

"""Tests: PyEMD's plateau guard drops the wrong boundary, dropping and injecting extrema on flat inputs."""
from extrema import correct_extrema, pyemd_extrema
from consequence import (boundary_plateau_spurious, emd_diverges_from_tiny_perturbation,
                         interior_plateau_dropped)
from excerpt import (D_BEFORE_IS_D_DEBS_MINUS_1_WRAPS_TO_LAST_DIFF_AT_DEBS0_ZERO,
                     LEFT_GUARD_TESTS_DEBS0_EQUALS_ONE,
                     RIGHT_GUARD_TESTS_FINS_LAST_EQUALS_LEN_S_MINUS_1)

S_INTERIOR = [-1.0, 1, 1, -2, 3, -1, 2, -3]
S_BOUNDARY = [3.0, 3, 0, 4, -1, 3, -2, 2, -3, 1, -1, 0, 2]


def test_model_interior_plateau_dropped_by_pyemd_guard():
    assert 2 not in pyemd_extrema(S_INTERIOR)[0]           # PyEMD drops the interior flat peak
    assert 2 in correct_extrema(S_INTERIOR)[0]             # correct guard keeps it


def test_model_boundary_plateau_spurious_in_pyemd_guard():
    assert 0 in pyemd_extrema(S_BOUNDARY)[0]               # PyEMD injects a boundary maximum
    assert 0 not in correct_extrema(S_BOUNDARY)[0]         # correct guard drops it


def test_real_interior_plateau_dropped():
    d = interior_plateau_dropped()
    assert d["peak_missing"] is True
    assert d["shifted_found"] is True                      # the same peak one sample over is found


def test_real_boundary_plateau_spurious():
    b = boundary_plateau_spurious()
    assert b["spurious_at_zero"] is True
    assert b["spurious_gone_after_perturb"] is True        # a 1e-9 tie-break removes it


def test_real_emd_diverges_reconstruction_exact():
    e = emd_diverges_from_tiny_perturbation()
    assert e["diverges"] is True                           # order-one IMF difference from 1e-9 change
    assert e["reconstruction_exact"] is True               # the sum bookkeeping is fine


def test_excerpt_flags():
    assert LEFT_GUARD_TESTS_DEBS0_EQUALS_ONE is True
    assert RIGHT_GUARD_TESTS_FINS_LAST_EQUALS_LEN_S_MINUS_1 is True
    assert D_BEFORE_IS_D_DEBS_MINUS_1_WRAPS_TO_LAST_DIFF_AT_DEBS0_ZERO is True


if __name__ == "__main__":
    fns = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for fn in fns:
        fn()
        print("ok", fn.__name__)
    print(f"\nall {len(fns)} tests passed")

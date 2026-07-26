# plateauwrap

PyEMD's default extrema finder augments the strict local maxima and minima with flat plateaus. A plateau
is a maximum when the difference rises into it and falls out of it, read as `d_before = d[debs - 1]` and
`d_after = d[fins]`, where `debs` and `fins` index the difference array. The left-boundary plateau has
`debs[0] == 0`, so `d[debs - 1]` is `d[-1]`, the signal's last difference, wrapping around to a slope with
nothing to do with the boundary, so that plateau must be dropped. The guard instead drops the plateau with
`debs[0] == 1`, which is a genuine interior plateau at samples 1 and 2 whose `d_before` is the well-defined
`d[0]`. An interior flat extremum is therefore silently dropped, while a left-boundary plateau is kept and
classified from the wrap-around last difference. The symmetric right guard uses `fins[-1] == len(S) - 1`,
the boundary index, which shows the left guard should test `debs[0] == 0`.

## The code

`PyEMD` (package `EMD-signal`), `PyEMD/EMD.py`, `_find_extrema_simple`, 1.10.0 and current `main`
(identical), lines 642-669:

```python
bad = d == 0
dd = np.diff(np.concatenate(([0], bad, [0])))
debs = np.nonzero(dd == 1)[0]        # plateau starts, indexing d
fins = np.nonzero(dd == -1)[0]       # plateau ends,   indexing d

if len(debs) > 0 and debs[0] == 1:              # drops an interior plateau (samples 1, 2)
    ...drop the first plateau...
if len(debs) > 0 and fins[-1] == len(S) - 1:    # right guard tests the boundary index
    ...drop the last plateau...
if len(debs) > 0:
    d_before = d[debs - 1]           # debs[0]==0 makes this d[-1], the last diff (wrap-around)
    d_after = d[fins]
```

The default `extrema_detection='simple'` reaches this block, and the trigger is repeated sample values,
which are ubiquitous in quantized, clipped, or held-onset signals. The fix is to test `debs[0] == 0`.

## What it does

The plateau logic with the guard buggy (`debs[0] == 1`) or correct (`debs[0] == 0`):

```
interior peak [1,2]: PyEMD maxima [4, 6], correct [2, 4, 6]
left-boundary plateau: PyEMD maxima [0, 3, 5, 7, 9], correct [3, 5, 7, 9]
```

Driving the real library:

```
interior plateau: PyEMD maxima [4, 6] vs correct [2, 4, 6]; peak at 2 missing=True
  shifted to [2,3]: PyEMD maxima [2, 5, 7], found=True

left-boundary plateau (last diff 2.0): PyEMD maxima [0, 3, 5, 7, 9] vs correct [3, 5, 7, 9]
  spurious max at 0=True; after 1e-9 perturb [3, 5, 7, 9], gone=True

full EMD on 1e-9-apart inputs: max|IMF diff| 0.3834 (diverges=True), reconstruction error 0.00e+00 (exact=True)
```

For `S = [-1, 1, 1, -2, ...]`, an interior flat peak at samples 1 and 2, the real finder returns maxima
`[4, 6]` and misses the peak; the same peak shifted one sample over is found, so the fault is the guard,
not the plateau content. For a signal whose first two samples are equal, the finder injects a maximum at
index 0 classified from the wrap-around last difference `d[-1] = 2`; perturbing the tied first sample by
`1e-9` removes it. Because the extrema drive the sifting, the two `1e-9`-apart signals decompose into IMFs
that differ by `0.38`, an order-one discontinuity, while reconstruction stays exact, so the fault is in
the IMF content, not the sum.

## Scope

The block runs on the default `extrema_detection='simple'` path with no special parameters, and plateaus
are standard EMD inputs. The failure is silent: the returned IMFs still sum to the signal, but a flat
extremum is missing or a boundary extremum is invented from an unrelated slope, so the decomposition is
wrong and discontinuous in the input. The error is an off-by-one on a boundary index, decisively exposed
by the correct symmetric right guard. The fix is `debs[0] == 0`.

## Layout

- `excerpt.py`: the plateau guards and the `d[debs - 1]` slope quoted with the flags that name the fault,
  and the symmetric right guard that shows the intended boundary index.
- `extrema.py`: the plateau extrema logic with the left guard dropping `debs[0] == 1` (PyEMD) or
  `debs[0] == 0` (correct), so the only difference is which plateau is dropped.
- `consequence.py`: the real `_find_extrema_simple`, the dropped interior peak, the spurious boundary
  maximum, and the order-one IMF divergence from a `1e-9` change with exact reconstruction.
- `test_plateauwrap.py`: the model PyEMD guard drops the interior peak and injects the boundary one while
  the correct guard does not, the real finder misses the peak and injects the boundary maximum, and the
  decomposition diverges while reconstruction stays exact.

## Reproduce

```
python extrema.py
python consequence.py
python test_plateauwrap.py
```

The plateau guards are quoted from current `main`; the extrema are produced by the real
`_find_extrema_simple`. The fix is to test `debs[0] == 0`.

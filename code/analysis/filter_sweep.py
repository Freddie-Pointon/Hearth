"""analysis/filter_sweep.py - is the 2 kHz low-pass in tap_model the right choice? (8 Dec 2026, offline)

Re-scores the learned direction model (tap_model: same 11 features, random forest 300 trees) on existing
runs with only the pre-feature filter changed. Baseline = causal 2nd-order Butterworth low-pass at 2 kHz
(current code); with it this script reproduces the logged numbers (T062+T063 -> T065 100 % per double tap,
earlier runs -> T071 31 %, -> T076 47 %, seed 0).

Score: per double tap, % of smooth angles within +/-30 deg and median |error|, mean of 3 random-forest seeds
(calibration case: 1 seed). Cross-run cases use both taps of every double tap (mass_checks.py used tap 1 only,
so T077/T079 -> T080 differ slightly from the 7 Dec log).

    py -m analysis.filter_sweep            (from C:\\IoT\\code; needs scikit-learn and scipy; ~8 min)
"""
from __future__ import annotations

import numpy as np
from scipy.signal import butter, sosfilt
from sklearn.ensemble import RandomForestClassifier

from . import tap_model as tm

SKIP = {"T062": {1, 2, 3}, "T079": {16, 17}}
TESTS = ["T060", "T061", "T062", "T063", "T065", "T071", "T073", "T075", "T076", "T077", "T079", "T080"]
# (label, low-pass order, low-pass corner Hz, high-pass corner Hz or None)
FILTERS = [("LP 2 kHz o2 (current)", 2, 2000, None), ("LP 500 Hz o2", 2, 500, None),
           ("LP 1 kHz o2", 2, 1000, None), ("LP 4 kHz o2", 2, 4000, None), ("LP 8 kHz o2", 2, 8000, None),
           ("LP 2 kHz o4", 4, 2000, None), ("BP 300 Hz-2 kHz", 2, 2000, 300)]
SEEDS = range(3)
Y_RUNS, M_RUNS = ["T062", "T063"], ["T071", "T073", "T075"]
CASES = [("same mount: T062+T063 -> T065", Y_RUNS, "T065"), ("same mount: T062 -> T063", ["T062"], "T063"),
         ("finger: T060 -> T061", ["T060"], "T061"), ("finger: T061 -> T060", ["T061"], "T060"),
         ("moved: T062+T063 -> T071", Y_RUNS, "T071"), ("moved: T071+T073 -> T075", ["T071", "T073"], "T075"),
         ("moved: 5 runs -> T076 (turned)", Y_RUNS + M_RUNS, "T076"), ("moved: T077 -> T080", ["T077"], "T080"),
         ("moved: T079 -> T080", ["T079"], "T080"), ("calibration: T076 leave-one-out", None, "T076")]


def make_filter(order, fc, hp):
    def f(x, fs):
        y = sosfilt(butter(order, fc, fs=fs, output="sos"), x, axis=1)
        if hp is not None:
            y = sosfilt(butter(2, hp, btype="high", fs=fs, output="sos"), y, axis=1)
        return y
    return f


def rf(seed):
    return RandomForestClassifier(n_estimators=300, random_state=seed, n_jobs=-1)


def ev_err(m, X, Y, E):
    out = []
    for g in dict.fromkeys(E):
        s = E == g
        p = m.predict_proba(X[s]).sum(axis=0)
        out.append(abs(tm.ang_err(tm.smooth_angle(m.classes_, p / p.sum()), Y[s][0])))
    return np.array(out)


def run_case(D, train, test, seed):
    if train is None:                                   # leave-one-double-tap-out within the test run
        X, Y, E = D[test]
        e = []
        for g in dict.fromkeys(E):
            s = E == g
            e.append(ev_err(rf(seed).fit(X[~s], Y[~s]), X[s], Y[s], E[s])[0])
        e = np.array(e)
    else:
        Xt, Yt, _ = (np.concatenate(p) for p in zip(*[D[t] for t in train]))
        Xs, Ys, Es = D[test]
        e = ev_err(rf(seed).fit(Xt, Yt), Xs, Ys, Es)
    return 100 * np.mean(e <= 30), float(np.median(e))


def main():
    original = tm.lowpass2k
    table = {}
    try:
        for label, order, fc, hp in FILTERS:
            tm.lowpass2k = make_filter(order, fc, hp)
            D = {t: tm.load_many([t], SKIP) for t in TESTS}
            for name, train, test in CASES:
                r = [run_case(D, train, test, s) for s in (SEEDS if train is not None else range(1))]
                table[(label, name)] = (np.mean([a for a, _ in r]), np.mean([m for _, m in r]),
                                        min(a for a, _ in r), max(a for a, _ in r))
            print(f"{label} done", flush=True)
    finally:
        tm.lowpass2k = original
    print("\n% within +/-30 deg per double tap (median |err| deg); mean of 3 seeds [seed range]")
    for name, _, _ in CASES:
        print(f"\n{name}")
        for label, *_ in FILTERS:
            a, m, lo, hi = table[(label, name)]
            print(f"   {label:24s} {a:4.0f} %  ({m:3.0f} deg)  [{lo:.0f}-{hi:.0f}]")
    print("\nGroup means (% within +/-30):")
    for grp in ("same mount", "finger", "moved", "calibration"):
        print(f"   {grp:12s} " + " | ".join(
            f"{label}: {np.mean([table[(label, n)][0] for n, _, _ in CASES if n.startswith(grp)]):.0f}"
            for label, *_ in FILTERS))


if __name__ == "__main__":
    main()

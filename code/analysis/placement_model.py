"""analysis/placement_model.py - leave-one-placement-out direction model (10 Dec 2026, T089 on).

Question: does a direction model trained on some puck placements work on a placement it has never
seen (other position / orientation on the same table)?

Per tap (tap 1 always; tap 2 only if the gap is >= 180 ms, earlier ones are ringing) the
tap_model features are used: AIC / first-peak / 20 %-crossing lags B-A, C-A, log amplitude ratios
B/A, C/A, first-bump signs A, B, C (2 kHz low-pass). Random forest as tap_model.make_model.
Options compared:
  norm - per placement, subtract each pair feature's median over all that placement's taps
         (removes fixed per-channel timing / sensitivity offsets; needs taps from all directions)
  aug  - symmetry augmentation: the three channels are relabelled by the triangle's rotations
         (+120, +240 deg) and mirror (swap B and C, angle -> -angle), giving 6 copies per tap.
Score per double tap: smooth angle (probability-weighted circular mean), % within +/-30 deg.

    py -m analysis.placement_model T089 T090 ...      (from C:\\IoT\\code; needs scikit-learn)
"""
import csv
import sys

import numpy as np

from . import common as cm
from . import tap_model as tm

D = {}

# Taps made at a different spot from their block's tag (user reports). event id -> true angle.
# T084: event 20 tagged 180, tapped at 240.
# T091: events 133, 134 tagged 330 knuckle near, actually finger far at 300.
# T093: event 37 tagged 90 knuckle near, actually tapped at 60.
CORRECTIONS = {"T084": {20: 240}, "T091": {133: 300, 134: 300}, "T093": {37: 60}}


def load(t, min_gap=180):
    d = cm.find_test_dir(t)
    rows = {int(r["event_id"]): r for r in csv.DictReader(open(d / "events.csv"))}
    X, Y, E = tm.load_test(d)
    eid = np.array([int(e.split(":")[1]) for e in E])
    k = np.r_[1, [2 if E[i] == E[i - 1] else 1 for i in range(1, len(E))]]
    gap = np.array([float(rows[e]["gap_ms"] or "nan") for e in eid])
    keep = (k == 1) | ((k == 2) & (gap >= min_gap))
    Y = Y.copy()
    for e, ang in CORRECTIONS.get(t.upper(), {}).items():
        Y[eid == e] = ang
    return np.nan_to_num(X[keep]), Y[keep], np.array([f"{t}:{e}" for e in eid[keep]])


# feature layout: 0 AIC B-A, 1 AIC C-A, 2 peak B-A, 3 peak C-A, 4 20% B-A, 5 20% C-A,
#                 6 log amp B/A, 7 log amp C/A, 8 sign A, 9 sign B, 10 sign C
def per_ch(X):
    out = [np.stack([np.zeros(len(X)), X[:, i], X[:, i + 1]], 1) for i in (0, 2, 4, 6)]
    out.append(X[:, 8:11])
    return out


def from_ch(chs):
    cols = []
    for c in chs[:4]:
        cols += [c[:, 1] - c[:, 0], c[:, 2] - c[:, 0]]
    return np.column_stack(cols + [chs[4]])


def permute(X, Y, perm, amap):
    return from_ch([c[:, perm] for c in per_ch(X)]), amap(Y) % 360


def augment(X, Y):
    Xs, Ys = [X], [Y]
    rot = [2, 0, 1]                     # (A', B', C') = (C, A, B)  ->  angle + 120
    Xr, Yr = X, Y
    for _ in range(2):
        Xr, Yr = permute(Xr, Yr, rot, lambda y: y + 120)
        Xs.append(Xr); Ys.append(Yr)
    Xm, Ym = permute(X, Y, [0, 2, 1], lambda y: -y)   # mirror about the A axis
    Xs.append(Xm); Ys.append(Ym)
    for _ in range(2):
        Xm, Ym = permute(Xm, Ym, rot, lambda y: y + 120)
        Xs.append(Xm); Ys.append(Ym)
    return np.vstack(Xs), np.concatenate(Ys)


def normalise(X):
    X = X.copy()
    X[:, :8] -= np.median(X[:, :8], 0)
    return X


def score(mod, X, Y, E):
    P = mod.predict_proba(X)
    cls = mod.classes_
    err = []
    for g in dict.fromkeys(E):
        s = E == g
        p = P[s].sum(0)
        err.append(abs(tm.ang_err(tm.smooth_angle(cls, p / p.sum()), Y[s][0])))
    err = np.array(err)
    return 100 * np.mean(err <= 30), np.median(err)


def run(train, test, norm=False, aug=False):
    Xa, Ya = [], []
    for t in train:
        X, Y, _ = D[t]
        X = normalise(X) if norm else X
        if aug:
            X, Y = augment(X, Y)
        Xa.append(X); Ya.append(Y)
    mod = tm.make_model().fit(np.vstack(Xa), np.concatenate(Ya))
    X, Y, E = D[test]
    return score(mod, normalise(X) if norm else X, Y, E)


def main(ids):
    D.update({t: load(t) for t in ids})
    for norm, aug in [(0, 0), (1, 0), (1, 1)]:
        res = []
        for t in ids:
            a, m = run([s for s in ids if s != t], t, norm, aug)
            res.append(a)
            print(f"norm={norm} aug={aug} test {t}: {a:.0f}% within +/-30, median {m:.0f} deg")
        print(f"  mean {np.mean(res):.0f}%")


if __name__ == "__main__":
    main(sys.argv[1:])

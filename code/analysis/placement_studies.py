"""analysis/placement_studies.py - follow-up studies on the placement data set (10 Dec 2026).

Reproduces the numbers logged for 10 Dec (build_log, T093 entry). Data: T089, T090, T091, T093
(centre of the dining table at 0 / 90 / 180 / 270 deg); T092 (disc A fouled) is not used.
Features and random forest as analysis/tap_model.py; loading, normalisation and symmetry
augmentation as analysis/placement_model.py. Score: % of double taps within +/-30 deg.

    py -m analysis.placement_studies curve      learning curve + per-placement + breakdown
    py -m analysis.placement_studies pairs      train on one placement, test on each other
    py -m analysis.placement_studies features   feature-set ablation (new vs same placement)
    py -m analysis.placement_studies pairing    simulated phone pairing (2-4 phones, 1 tap each)
    py -m analysis.placement_studies sweep      setup sweep: how many calibration taps

(from C:\\IoT\\code; needs scikit-learn; each takes a few minutes on a laptop)
"""
import csv
import itertools
import sys
import warnings

import numpy as np
from sklearn.ensemble import RandomForestClassifier

from . import common as cm
from . import placement_model as pm
from . import tap_model as tm

warnings.filterwarnings("ignore")
IDS = ["T089", "T090", "T091", "T093"]
ROT = {"T089": 0, "T090": 90, "T091": 180, "T093": 270}
TAG = {}


def setup():
    pm.D.update({t: pm.load(t) for t in IDS})
    for t in IDS:
        for r in csv.DictReader(open(cm.find_test_dir(t) / "events.csv")):
            d = dict(kv.split("=") for kv in r["tags"].split())
            TAG[f"{t}:{int(r['event_id'])}"] = (d["tool"], d["dist"])


def errors(mod, X, Y, E):
    P = mod.predict_proba(X)
    out = []
    for g in dict.fromkeys(E):
        s = E == g
        p = P[s].sum(0)
        out.append((g, abs(tm.ang_err(tm.smooth_angle(mod.classes_, p / p.sum()), Y[s][0]))))
    return out


def fit(train, norm, aug, cols=slice(None)):
    Xa, Ya = [], []
    for t in train:
        X, Y, _ = pm.D[t]
        X = pm.normalise(X) if norm else X
        if aug:
            X, Y = pm.augment(X, Y)
        Xa.append(X[:, cols]); Ya.append(Y)
    return tm.make_model().fit(np.vstack(Xa), np.concatenate(Ya))


def test(mod, t, norm, cols=slice(None)):
    X, Y, E = pm.D[t]
    return errors(mod, (pm.normalise(X) if norm else X)[:, cols], Y, E)


def pct(e):
    e = np.array([x[1] for x in e])
    return 100 * np.mean(e <= 30), np.median(e)


def curve():
    for norm, aug in [(0, 0), (1, 1)]:
        allerr = []
        for t in IDS:
            e = test(fit([s for s in IDS if s != t], norm, aug), t, norm)
            allerr += e
            print(f"norm={norm} aug={aug} test {t}: {pct(e)[0]:.0f}%")
        print(f"norm={norm} aug={aug} all: {pct(allerr)[0]:.0f}% (median {pct(allerr)[1]:.0f} deg)")
        if norm:
            for name, f in [("knuckle", lambda g: g[0] == "knuckle"), ("finger", lambda g: g[0] == "finger"),
                            ("near", lambda g: g[1] == "12"), ("far", lambda g: g[1] == "far")]:
                print(f"  {name}: {pct([x for x in allerr if f(TAG[x[0]])])[0]:.0f}%")
    for k in (1, 2, 3):
        a, b = [], []
        for t in IDS:
            for tr in itertools.combinations([s for s in IDS if s != t], k):
                a.append(pct(test(fit(tr, 1, 1), t, 1))[0]); b.append(pct(test(fit(tr, 0, 0), t, 0))[0])
        print(f"{k} training placements: norm+aug {np.mean(a):.0f}%  raw {np.mean(b):.0f}%")


def pairs():
    for norm, aug in [(0, 0), (1, 1)]:
        print(f"norm={norm} aug={aug}  train (rows) -> test (columns) {IDS}")
        for a in IDS:
            mod = fit([a], norm, aug)
            print(f"  {a} ({ROT[a]:3d})", ["-" if a == b else f"{pct(test(mod, b, norm))[0]:.0f}%" for b in IDS])


def features():
    sets = {"all 11": list(range(11)), "timing only": list(range(6)),
            "timing + sign": list(range(6)) + [8, 9, 10], "timing + loudness": list(range(8)),
            "loudness + sign": [6, 7, 8, 9, 10]}
    for name, cols in sets.items():
        new = np.mean([pct(test(fit([s for s in IDS if s != t], 1, 1, cols), t, 1, cols))[0] for t in IDS])
        same = []
        for t in IDS:
            X, Y, E = pm.D[t]
            ev = np.array(list(dict.fromkeys(E)))
            np.random.default_rng(0).shuffle(ev)
            ok = []
            for f in np.array_split(ev, 5):
                m = ~np.isin(E, f)
                ok += errors(tm.make_model().fit(X[m][:, cols], Y[m]), X[~m][:, cols], Y[~m], E[~m])
            same.append(pct(ok)[0])
        print(f"{name:18s} new placement {new:.0f}%   same placement (5-fold) {np.mean(same):.0f}%")


def pairing(same_type, trials=15):
    rng = np.random.default_rng(1)
    angles = np.arange(0, 360, 30)
    res = {}
    for t in IDS:
        Xg, Yg = [], []
        for s in IDS:
            if s != t:
                X, Y, _ = pm.D[s]
                X, Y = pm.augment(X, Y)
                Xg.append(X); Yg.append(Y)
        Xg, Yg = np.vstack(Xg), np.concatenate(Yg)
        gen = tm.make_model().fit(Xg, Yg)                       # raw features: no test-placement statistics
        X, Y, E = pm.D[t]
        ev = {}
        for i, e in enumerate(E):
            ev.setdefault(e, []).append(i)
        evs = list(ev)
        evY = {e: Y[ev[e][0]] for e in evs}
        Pg = gen.predict_proba(X)
        for k in (2, 3, 4):
            for _ in range(trials):
                while True:
                    ph = np.sort(rng.choice(angles, k, replace=False))
                    if np.diff(np.r_[ph, ph[0] + 360]).min() >= 60:
                        break
                cal = [rng.choice([e for e in evs if evY[e] == a]) for a in ph]   # one pairing double tap each
                tests = [e for e in evs if evY[e] in ph and e not in cal
                         and (not same_type or TAG[e] == TAG[cal[list(ph).index(evY[e])]])]
                ci = [i for e in cal for i in ev[e]]
                calm = RandomForestClassifier(n_estimators=100, random_state=0).fit(X[ci], Y[ci])
                Pc = calm.predict_proba(X)
                for e in tests:
                    idx, true = ev[e], evY[e]
                    pc = Pc[idx].sum(0); pc = dict(zip(calm.classes_, pc / pc.sum()))
                    pg = Pg[idx].sum(0); pg = pg / pg.sum()
                    near = {a: sum(p for c, p in zip(gen.classes_, pg) if abs(tm.ang_err(c, a)) <= 15) for a in ph}
                    ag = tm.smooth_angle(gen.classes_, pg)
                    picks = {"calibration": max(pc, key=pc.get),
                             "general": ph[np.argmin([abs(tm.ang_err(ag, a)) for a in ph])],
                             "combined": max(ph, key=lambda a: np.log(pc.get(a, 0) + 1e-3) + np.log(near[a] + 1e-3))}
                    for m, p in picks.items():
                        res.setdefault((k, m), []).append(p == true)
    print("later tap of the same type as the pairing tap" if same_type else "later tap of any type")
    for k in (2, 3, 4):
        print(f"  {k} phones: " + "  ".join(f"{m} {100 * np.mean(res[(k, m)]):.0f}%"
                                            for m in ("calibration", "general", "combined")))


def sweep(trials=10):
    rng = np.random.default_rng(0)
    filters = {"knuckle near": lambda g: g == ("knuckle", "12"), "knuckle near+far": lambda g: g[0] == "knuckle",
               "near, knuckle+finger": lambda g: g[1] == "12", "everything": lambda g: True}
    designs = [("12 spots x1", list(range(0, 360, 30)), 1), ("12 spots x2", list(range(0, 360, 30)), 2),
               ("6 spots x2", list(range(0, 360, 60)), 2)]
    for fname, f in filters.items():
        for dname, spots, k in designs:
            errs = []
            for t in IDS:
                X, Y, E = pm.D[t]
                keep = np.array([f(TAG[e]) for e in E])
                X, Y, E = X[keep], Y[keep], E[keep]
                evs = np.array(list(dict.fromkeys(E)))
                evY = np.array([Y[E == e][0] for e in evs])
                for _ in range(trials):
                    cal = []
                    for a in spots:
                        pool = evs[evY == a]
                        if len(pool) > k:
                            cal += list(rng.choice(pool, k, replace=False))
                    m = np.isin(E, cal)
                    errs += errors(tm.make_model().fit(X[m], Y[m]), X[~m], Y[~m], E[~m])
            a, med = pct(errs)
            print(f"{fname:22s} {dname:12s}: {a:.0f}% within +/-30, median {med:.0f} deg")


if __name__ == "__main__":
    setup()
    cmd = sys.argv[1] if len(sys.argv) > 1 else "curve"
    {"curve": curve, "pairs": pairs, "features": features, "sweep": sweep,
     "pairing": lambda: (pairing(False), pairing(True))}[cmd]()

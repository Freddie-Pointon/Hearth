"""analysis/mass_checks.py - is 500 g on a plate over the legs too much? (7 Dec 2026, T077-T080)

Reproduces the numbers in the T077-T080 workbook entries:
  1. per run: double taps where the real 2nd tap was found (gap 150-400 ms), ringing, disc peaks, clipping
  2. per run: learned model trained and tested on the same run (leave-one-double-tap-out), tap 1 only
  3. per run: calibration with one double tap per spot, test on the rest (mean over every choice)
  4. cross-run: T079 (mass loose) -> T080 (mass taped) and back
  5. T080: tap 2 (arrives while the plate still rings) scored by a tap-1 model
Runs are compared on the six spots used under the plate: 90, 120, 150, 240, 270, 300 deg.

    py -m analysis.mass_checks            (from C:\\IoT\\code; needs scikit-learn)
"""
from __future__ import annotations

import csv
from pathlib import Path

import numpy as np

from . import common as cm
from . import double_tap as dt
from . import tap_model as tm

RUNS = {"T077": "per-leg loads (C14)", "T079": "board + 500 g, mass loose (C15)",
        "T080": "board + 500 g, mass taped (C15)"}
SKIP = {"T079": {16, 17}}                      # laptop knocks at 240 deg (user, 7 Dec)
SPOTS = (90, 120, 150, 240, 270, 300)
REAL_GAP_MS = (150.0, 400.0)                   # user's real 2nd taps sat at ~170-250 ms
CLIP_MV = 1500.0


def rows(t):
    d = cm.find_test_dir(t)
    out = []
    for r in csv.DictReader(open(Path(d) / dt.EVENTS, newline="", encoding="utf-8")):
        eid = int(r["event_id"])
        ang = cm.fnum(cm.parse_tags(r.get("tags", "")).get("angle"))
        if eid in SKIP.get(t, ()) or str(r.get("flag", "")).lower() == "bad" or int(round(ang)) not in SPOTS:
            continue
        out.append((eid, int(round(ang)), r))
    return d, out


def taps(t):
    """Features per tap snapshot: X, true angle, event id, tap number (1/2), real-2nd-tap flag."""
    d, rs = rows(t)
    X, Y, E, K, R = [], [], [], [], []
    for eid, ang, r in rs:
        e = dt.load_event(Path(d) / "data" / f"evt_{eid:04d}.npz")
        gap = cm.fnum(r.get("gap_ms"))
        real2 = bool(np.isfinite(gap) and REAL_GAP_MS[0] <= gap <= REAL_GAP_MS[1])
        for k in (1, 2):
            adc = e[f"adc{k}"]
            if adc.shape[1] == 0:
                continue
            fs = e["fs_per_channel"]
            x = adc.astype(float) * cm.MV_PER_COUNT
            x -= x[:, :int(3e-3 * fs)].mean(axis=1)[:, None]
            tp = dict(y=tm.lowpass2k(x, fs), fs=fs, ti=e[f"trig{k}"], skew=e["skew_us"])
            X.append(tm.tap_features(tp)); Y.append(ang); E.append(eid); K.append(k); R.append(real2)
    return tuple(np.array(v) for v in (X, Y, E, K, R))


def ev_err(model, X, Y, E):
    out = []
    for g in dict.fromkeys(E):
        s = E == g
        p = model.predict_proba(X[s]).sum(axis=0)
        out.append(abs(tm.ang_err(tm.smooth_angle(model.classes_, p / p.sum()), Y[s][0])))
    return np.array(out)


def summary(t):
    _, rs = rows(t)
    gaps = np.array([cm.fnum(r["gap_ms"]) for _, _, r in rs])
    real = np.sum((gaps >= REAL_GAP_MS[0]) & (gaps <= REAL_GAP_MS[1]))
    false = np.sum((gaps >= 100) & (gaps < REAL_GAP_MS[0]))
    rearm = np.array([cm.fnum(r["rearm_ms"]) for _, _, r in rs])
    pk = np.array([[cm.fnum(r[f"t1_peak_mV_{c}"]) for c in "ABC"] for _, _, r in rs])
    return dict(n=len(rs), real=int(real), false=int(false), died=int(np.isfinite(rearm).sum()),
                died_med=float(np.nanmedian(rearm)) if np.isfinite(rearm).any() else np.nan,
                pk_med=np.nanmedian(pk, 0), pk_max=np.nanmax(pk, 0), clip=int((pk > CLIP_MV).any(1).sum()))


def loo(X, Y, E):
    errs = []
    for g in dict.fromkeys(E):
        tr = E != g
        m = tm.make_model().fit(X[tr], Y[tr])
        errs.append(ev_err(m, X[~tr], Y[~tr], E[~tr])[0])
    e = np.array(errs)
    return 100 * np.mean(e <= 30), float(np.median(e)), len(e)


def calibration(X, Y, E):
    """One double tap per spot as training, the rest as test; mean over every k-th-tap choice."""
    ev = list(dict.fromkeys(E))
    by = {}
    for g in ev:
        by.setdefault(int(Y[E == g][0]), []).append(g)
    acc, med = [], []
    for k in range(max(len(v) for v in by.values())):
        cal = [v[k] for v in by.values() if k < len(v)]
        if len(cal) < len(by):
            continue
        c = np.isin(E, cal)
        m = tm.make_model().fit(X[c], Y[c])
        e = ev_err(m, X[~c], Y[~c], E[~c])
        acc.append(100 * np.mean(e <= 30)); med.append(np.median(e))
    return float(np.mean(acc)), float(np.mean(med)), len(acc)


def main():
    D = {}
    print("1. detection and discs (six plate spots; tap 1 peaks)")
    for t, name in RUNS.items():
        s = summary(t)
        print(f"   {t} {name}: {s['n']} double taps | real 2nd tap {s['real']} | false 2nd tap (100-150 ms) "
              f"{s['false']} | ringing died {s['died']}/{s['n']} (median {s['died_med']:.0f} ms) | peak A/B/C "
              f"median {'/'.join(f'{v:.0f}' for v in s['pk_med'])} max {'/'.join(f'{v:.0f}' for v in s['pk_max'])}"
              f" mV | >{CLIP_MV:.0f} mV: {s['clip']}")
        D[t] = taps(t)
    print("2. same-run model, tap 1 only, leave-one-double-tap-out (% within +/-30, median, n)")
    for t in RUNS:
        X, Y, E, K, _ = D[t]
        a, m, n = loo(X[K == 1], Y[K == 1], E[K == 1])
        print(f"   {t}: {a:3.0f} %  {m:3.0f} deg  (n={n})")
    print("3. calibration, tap 1 only, 1 double tap per spot (mean % within +/-30, median, repeats)")
    for t in RUNS:
        X, Y, E, K, _ = D[t]
        a, m, n = calibration(X[K == 1], Y[K == 1], E[K == 1])
        print(f"   {t}: {a:3.0f} %  {m:3.0f} deg  ({n} repeats)")
    print("4. cross-run, tap 1 only")
    for tr, te in [("T079", "T080"), ("T080", "T079"), ("T077", "T080"), ("T077", "T079")]:
        Xa, Ya, Ea, Ka, _ = D[tr]; Xb, Yb, Eb, Kb, _ = D[te]
        m = tm.make_model().fit(Xa[Ka == 1], Ya[Ka == 1])
        e = ev_err(m, Xb[Kb == 1], Yb[Kb == 1], Eb[Kb == 1])
        print(f"   {tr} -> {te}: {100 * np.mean(e <= 30):3.0f} %  {np.median(e):3.0f} deg")
    print("5. T080: real 2nd taps scored by a model trained on the other events' tap 1 (leave-one-event-out)")
    X, Y, E, K, R = D["T080"]
    e1, e2 = [], []
    for g in dict.fromkeys(E[(K == 2) & R]):
        tr = (K == 1) & (E != g)
        m = tm.make_model().fit(X[tr], Y[tr])
        for k, lst in ((1, e1), (2, e2)):
            s = (E == g) & (K == k)
            lst.append(ev_err(m, X[s], Y[s], E[s])[0])
    e1, e2 = np.array(e1), np.array(e2)
    print(f"   same events: tap 1 {100 * np.mean(e1 <= 30):.0f} % ({np.median(e1):.0f} deg) vs tap 2 "
          f"{100 * np.mean(e2 <= 30):.0f} % ({np.median(e2):.0f} deg), n={len(e1)}")


if __name__ == "__main__":
    main()

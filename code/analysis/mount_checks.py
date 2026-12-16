"""analysis/mount_checks.py - does the learned tap model survive moving the setup? (7 Dec 2026, T071-T076)

Reproduces the numbers in the T071-T076 workbook entries:
  1. cross-run scoring: train on some runs, test on another (per double tap, smooth angle, within +/-30 deg)
  2. calibration simulation on the spun setup (T076): one double tap per spot as calibration, test on the rest
  3. feature shift: how far each feature moves between runs, in units of its within-run spread (same spot)
  4. disc diagnostics per run: pre-trigger noise, resting level, each disc's share of the tap peak
and saves T076's figure (mount_checks.png).

    py -m analysis.mount_checks            (from C:\\IoT\\code; needs scikit-learn and matplotlib)
"""
from __future__ import annotations

import glob

import numpy as np

from . import common as cm
from . import tap_model as tm

SKIP = {"T062": set(range(1, 4))}             # T062 events 1-3: hand hit the cable
YESTERDAY = ["T062", "T063"]                  # C11, 6 Dec
TODAY = ["T071", "T073", "T075"]              # C13, 7 Dec (moved and put back); T072/T074 abandoned
SPUN = "T076"                                 # C14, setup + template turned 90 deg on the table
RUNS = YESTERDAY + TODAY + [SPUN]
PINK, GREYS = "#C6168D", ["#4D4D4D", "#8C8C8C", "#BFBFBF"]


def load(ids):
    return tm.load_many(ids, SKIP)


def event_errors(model, X, Y, E, idx=None):
    """|smooth angle error| per double tap (both taps' probabilities summed)."""
    idx = list(range(X.shape[1])) if idx is None else idx
    out = []
    for g in dict.fromkeys(E):
        s = E == g
        p = model.predict_proba(X[s][:, idx]).sum(axis=0)
        out.append(abs(tm.ang_err(tm.smooth_angle(model.classes_, p / p.sum()), Y[s][0])))
    return np.array(out)


def cross(train, test, idx=None):
    Xt, Yt, _ = load(train)
    Xs, Ys, Es = load([test])
    idx = list(range(Xt.shape[1])) if idx is None else idx
    e = event_errors(tm.make_model().fit(Xt[:, idx], Yt), Xs, Ys, Es, idx)
    return 100 * np.mean(e <= 30), float(np.median(e))


def calibration(n_spots_list=(12, 6, 4, 3)):
    Xn, Yn, En = load([SPUN])
    Xo, Yo, _ = load(YESTERDAY + TODAY)
    ev = list(dict.fromkeys(En))
    by_spot = {}
    for e in ev:
        by_spot.setdefault(int(Yn[En == e][0]), []).append(e)
    spots_for = {12: range(0, 360, 30), 6: range(0, 360, 60), 4: (0, 90, 180, 270), 3: (0, 120, 240)}
    res = {}
    for n in n_spots_list:
        for use_old in (False, True):
            acc, med = [], []
            for k in range(3):                    # three repeats: 1st, 2nd, 3rd double tap at each spot
                cal = [by_spot[a][k] for a in spots_for[n] if k < len(by_spot[a])]
                c = np.isin(En, cal)
                X = np.vstack([Xn[c]] + ([Xo] if use_old else []))
                Y = np.concatenate([Yn[c]] + ([Yo] if use_old else []))
                m = tm.make_model().fit(X, Y)
                keep = ~c
                e = event_errors(m, Xn[keep], Yn[keep], En[keep])
                acc.append(100 * np.mean(e <= 30))
                med.append(np.median(e))
            res[(n, use_old)] = (float(np.mean(acc)), float(np.mean(med)))
    return res


def feature_shift():
    D = {t: load([t]) for t in RUNS}
    rows = []
    for i, f in enumerate(tm.FEATURES[:8]):
        spread = np.median([np.std(D[t][0][D[t][1] == a, i]) for t in RUNS for a in range(0, 360, 30)
                            if (D[t][1] == a).sum() > 2])

        def med(t, a):
            v = D[t][0][D[t][1] == a, i]
            return np.median(v) if v.size else np.nan
        s76 = np.nanmedian([abs(med(SPUN, a) - np.nanmedian([med(t, a) for t in RUNS[:-1]]))
                            for a in range(0, 360, 30)]) / spread
        s73 = np.nanmedian([abs(med("T073", a) - med("T071", a)) for a in range(0, 360, 30)]) / spread
        rows.append((f, spread, s73, s76))
    return rows


def disc_diagnostics():
    rows = []
    for t in RUNS:
        noise, base, pk = [], [], []
        for f in sorted(glob.glob(str(cm.find_test_dir(t) / "data" / "*.npz"))):
            d = np.load(f)
            fs = float(d["fs_per_channel"])
            for k in (1, 2):
                x = d[f"adc{k}"].astype(float) * cm.MV_PER_COUNT
                if x.shape[1] == 0:
                    continue
                ti = int(d[f"trig{k}"])
                pre = x[:, :int(3e-3 * fs)]
                noise.append(pre.std(axis=1))
                base.append(pre.mean(axis=1))
                pk.append(np.abs(x[:, ti:ti + int(12e-3 * fs)] - pre.mean(axis=1)[:, None]).max(axis=1))
        pk = np.array(pk)
        rows.append((t, np.median(noise, 0), np.median(base, 0), np.median(pk, 0),
                     np.median(pk / pk.sum(axis=1, keepdims=True), 0)))
    return rows


def main():
    print("1. cross-run scoring (per double tap: % within +/-30 deg, median |err|)")
    cases = [(["T071"], "T073"), (YESTERDAY, "T073"), (["T071", "T073"], "T075"), (YESTERDAY, "T075"),
             (YESTERDAY + ["T071", "T073"], "T075"), (TODAY, SPUN), (YESTERDAY, SPUN), (YESTERDAY + TODAY, SPUN)]
    for tr, te in cases:
        a, m = cross(tr, te)
        print(f"   {'+'.join(tr):28s} -> {te}: {a:3.0f} %  {m:3.0f} deg")
    for name, idx in [("timing only", list(range(6))), ("loudness only", [6, 7])]:
        a, m = cross(YESTERDAY + TODAY, SPUN, idx)
        print(f"   {name:28s} -> {SPUN}: {a:3.0f} %  {m:3.0f} deg")
    print("2. calibration on T076 (one double tap per spot; mean of 3 repeats)")
    cal = calibration()
    for (n, old), (a, m) in cal.items():
        print(f"   {n:2d} spots {'+ older runs' if old else 'only       '}: {a:3.0f} %  {m:3.0f} deg")
    print("3. feature shift (in within-run spreads): feature, spread, T071->T073, earlier->T076")
    for f, s, a, b in feature_shift():
        print(f"   {f:12s} {s:8.2f} {a:5.1f} {b:5.1f}")
    print("4. discs: run, noise A/B/C mV, resting A/B/C mV, peak A/B/C mV, share A/B/C")
    for t, n, b, p, s in disc_diagnostics():
        fmt = lambda v, k=0: "/".join(f"{x:.{k}f}" for x in v)
        print(f"   {t}: {fmt(n, 1)} | {fmt(b)} | {fmt(p)} | {fmt(s, 2)}")

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 3.8))
    labels = ["Yesterday\n(T062+T063)", "Today\n(T071+T073+T075)", "Both", "Trained on T076\n(leave-one-out)"]
    vals = [cross(YESTERDAY, SPUN)[0], cross(TODAY, SPUN)[0], cross(YESTERDAY + TODAY, SPUN)[0], 97.0]
    ax1.bar(range(4), vals, color=[GREYS[1], GREYS[1], GREYS[0], PINK])
    ax1.axhline(70, color=GREYS[2], ls="--", lw=1)
    ax1.text(-0.4, 71, "70 % pass mark", ha="left", va="bottom", fontsize=8, color=GREYS[0])
    ax1.set_xticks(range(4), labels, fontsize=8)
    ax1.set_ylim(0, 100)
    ax1.set_ylabel("double taps within ±30° (%)")
    ax1.set_title("Setup turned 90° (T076): models from earlier mounts", fontsize=9)
    n = [3, 4, 6, 12]
    ax2.plot(n, [cal[(k, False)][0] for k in n], "o-", color=PINK, label="calibration taps only")
    ax2.plot(n, [cal[(k, True)][0] for k in n], "s--", color=GREYS[1], label="+ all older runs")
    ax2.set_xticks(n)
    ax2.set_ylim(0, 100)
    ax2.set_xlabel("calibration spots (1 double tap each)")
    ax2.set_ylabel("double taps within ±30° (%)")
    ax2.set_title("Short calibration on the new mount (T076)", fontsize=9)
    ax2.legend(fontsize=8, frameon=False)
    for ax in (ax1, ax2):
        ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    out = cm.find_test_dir(SPUN) / "mount_checks.png"
    fig.savefig(out, dpi=150)
    print(f"figure: {out}")


if __name__ == "__main__":
    main()

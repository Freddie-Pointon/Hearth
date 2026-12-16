"""analysis/tap_model.py - learned tap-direction model for double-tap tests (6 Dec 2026).

Why: on the dining table the plain plane-wave TDOA (angle.py) only works for sharp taps (pen,
T058/T059). Finger and knuckle taps are dominated by slow bending of the whole top, and disc B
(P4) gives a large bump wherever you tap, so onset timing fails (T060-T062). Combining several
weak clues in a small classifier recovers the direction.

Features per tap (one snapshot, discs A/B/C, after a causal 2nd-order Butterworth low-pass at 2 kHz):
    AIC onset lags        B-A, C-A   (AIC change point, window -6..+4 ms around the trigger)
    first-bump peak lags  B-A, C-A   (first local max of |x| after it passes 30 % of its own max)
    20 %-crossing lags    B-A, C-A   (first sample above 20 % of each disc's own max)
    log amplitude ratios  B/A, C/A   (max |x| in -6..+8 ms)
    first-bump sign       A, B, C
Model: random forest, 300 trees, random_state 0, classes = the tagged angles of the training spots.
Outputs per tap: nearest trained spot, and a "smooth angle" = circular mean of the class angles
weighted by the predicted probabilities (lets the model answer between trained spots).
Per double tap: class probabilities of both taps are summed.

Usage (from C:\\IoT\\code):
    py -m analysis.tap_model --train T062 T063 --test T065        train on some tests, test on others
    py -m analysis.tap_model --loeo T060                           leave-one-event-out within tests
    py -m analysis.tap_model --train T062 --test T063 --skip T062:1-3   drop events (e.g. hand hit cable)
Needs scikit-learn:  py -m pip install scikit-learn   (scipy optional, used only for speed).
"""
from __future__ import annotations

import argparse
import csv
from pathlib import Path

import numpy as np

from . import common as cm
from . import double_tap as dt

LP_HZ = 2000.0
FEATURES = ["AIC B-A", "AIC C-A", "peak B-A", "peak C-A", "20% B-A", "20% C-A",
            "log amp B/A", "log amp C/A", "sign A", "sign B", "sign C"]


def ang_err(a, b):
    return (a - b + 180.0) % 360.0 - 180.0


# ---- signal processing --------------------------------------------------------------------------
def lowpass2k(x: np.ndarray, fs: float) -> np.ndarray:
    """Causal 2nd-order Butterworth low-pass at LP_HZ, zero initial state (x is baseline-removed)."""
    try:
        from scipy.signal import butter, sosfilt
        return sosfilt(butter(2, LP_HZ, fs=fs, output="sos"), x, axis=1)
    except ImportError:
        b0, b1, b2, a1, a2 = cm._lp_biquad(LP_HZ, fs, 1 / np.sqrt(2))
        out = np.zeros_like(x)
        for ch in range(x.shape[0]):
            x1 = x2 = y1 = y2 = 0.0
            for n, xn in enumerate(x[ch]):
                yn = b0 * xn + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2
                out[ch, n] = yn
                x2, x1, y2, y1 = x1, xn, y1, yn
        return out


def _win(tp, a_ms, b_ms):
    return int(tp["ti"] + a_ms * 1e-3 * tp["fs"]), int(tp["ti"] + b_ms * 1e-3 * tp["fs"])


def _t_us(tp, idx):
    return (np.array(idx) - tp["ti"]) / tp["fs"] * 1e6 + np.arange(3) * tp["skew"]


def first_peak(tp, frac=0.3):
    a, b = _win(tp, -6, 8)
    out = []
    for ch in range(3):
        v = np.abs(tp["y"][ch, a:b])
        j = int(np.flatnonzero(v > frac * v.max())[0])
        while j + 1 < len(v) and v[j + 1] >= v[j]:
            j += 1
        out.append(a + j)
    return _t_us(tp, out)


def first_cross(tp, frac=0.2):
    a, b = _win(tp, -6, 8)
    out = []
    for ch in range(3):
        v = np.abs(tp["y"][ch, a:b])
        out.append(a + int(np.flatnonzero(v > frac * v.max())[0]))
    return _t_us(tp, out)


def aic(tp):
    a, b = _win(tp, -6, 4)
    out = []
    for ch in range(3):
        x = tp["y"][ch, a:b]
        n = len(x)
        cs, cs2 = np.cumsum(x), np.cumsum(x ** 2)
        best = (np.inf, 0)
        for k in range(20, n - 20, 2):
            v1 = cs2[k - 1] / k - (cs[k - 1] / k) ** 2
            m2 = (cs[-1] - cs[k - 1]) / (n - k)
            v2 = (cs2[-1] - cs2[k - 1]) / (n - k) - m2 ** 2
            val = k * np.log(max(v1, 1e-9)) + (n - k - 1) * np.log(max(v2, 1e-9))
            if val < best[0]:
                best = (val, k)
        out.append(a + best[1])
    return _t_us(tp, out)


def tap_features(tp) -> list[float]:
    ta, tpk, tc = aic(tp), first_peak(tp), first_cross(tp)
    a, b = _win(tp, -6, 8)
    seg = tp["y"][:, a:b]
    amp = np.abs(seg).max(axis=1)
    sgn = [float(np.sign(seg[ch][np.flatnonzero(np.abs(seg[ch]) > 0.3 * amp[ch])[0]])) for ch in range(3)]
    la = np.log(amp)
    return [ta[1] - ta[0], ta[2] - ta[0], tpk[1] - tpk[0], tpk[2] - tpk[0], tc[1] - tc[0], tc[2] - tc[0],
            la[1] - la[0], la[2] - la[0], *sgn]


# ---- data -----------------------------------------------------------------------------------------
def load_test(test_dir: Path, skip=()) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Features, true angle (angle= tag) and event id for every tap snapshot of a double-tap test."""
    X, Y, E = [], [], []
    for r in csv.DictReader(open(Path(test_dir) / dt.EVENTS, newline="", encoding="utf-8")):
        eid = int(r["event_id"])
        if eid in skip or str(r.get("flag", "")).lower() == "bad":
            continue
        true = cm.fnum(cm.parse_tags(r.get("tags", "")).get("angle"))
        if not np.isfinite(true):
            continue
        e = dt.load_event(Path(test_dir) / "data" / f"evt_{eid:04d}.npz")
        for k in (1, 2):
            adc = e[f"adc{k}"]
            if adc.shape[1] == 0:
                continue
            fs = e["fs_per_channel"]
            x = adc.astype(float) * cm.MV_PER_COUNT
            x -= x[:, :int(3e-3 * fs)].mean(axis=1)[:, None]
            tp = dict(y=lowpass2k(x, fs), fs=fs, ti=e[f"trig{k}"], skew=e["skew_us"])
            X.append(tap_features(tp))
            Y.append(int(round(true)))
            E.append(f"{Path(test_dir).name[:4]}:{eid}")
    return np.array(X), np.array(Y), np.array(E)


def load_many(ids, skips) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    parts = [load_test(cm.find_test_dir(t), skips.get(t.upper(), ())) for t in ids]
    return tuple(np.concatenate(p) for p in zip(*parts))


# ---- model ----------------------------------------------------------------------------------------
def make_model():
    from sklearn.ensemble import RandomForestClassifier
    return RandomForestClassifier(n_estimators=300, random_state=0)


def smooth_angle(classes, proba) -> float:
    a = np.radians(classes.astype(float))
    return float(np.degrees(np.arctan2(proba @ np.sin(a), proba @ np.cos(a))) % 360.0)


def score(model, X, Y, E) -> list[str]:
    P = model.predict_proba(X)
    cls = model.classes_
    spot = cls[P.argmax(axis=1)]
    sm = np.array([smooth_angle(cls, p) for p in P])
    trained = set(cls.tolist())
    tol = np.array([0 if y in trained else 15 for y in Y])  # unseen spot: a neighbouring trained spot counts
    e_spot = np.abs(ang_err(spot, Y))
    e_sm = np.abs(ang_err(sm, Y))
    ev_sp, ev_sm, ev_y = [], [], []
    for g in dict.fromkeys(E):
        s = E == g
        p = P[s].sum(axis=0)
        ev_sp.append(cls[p.argmax()])
        ev_sm.append(smooth_angle(cls, p / p.sum()))
        ev_y.append(Y[s][0])
    ev_sp, ev_sm, ev_y = map(np.array, (ev_sp, ev_sm, ev_y))
    if not (set(Y.tolist()) <= trained):
        lines_note = f"(untrained test spots: {sorted(set(Y.tolist()) - trained)})"
    else:
        lines_note = ""
    lab = "right spot (or a neighbouring trained spot if the true spot was not trained)"
    f = lambda e, lim: f"{100 * np.mean(e <= lim):.0f}% ({int(np.sum(e <= lim))}/{e.size})"
    ev_tol = np.array([0 if y in trained else 15 for y in ev_y])
    lines = [f"per tap ({len(Y)}): {lab} {f(e_spot, tol)} | within +/-30 {f(e_spot, 30)} | "
             f"smooth angle median |err| {np.median(e_sm):.0f} deg, within +/-30 {f(e_sm, 30)}",
             f"per double tap ({len(ev_y)}): {lab} {f(np.abs(ang_err(ev_sp, ev_y)), ev_tol)} | "
             f"smooth angle median |err| {np.median(np.abs(ang_err(ev_sm, ev_y))):.0f} deg, "
             f"within +/-30 {f(np.abs(ang_err(ev_sm, ev_y)), 30)}"]
    if lines_note:
        lines.append(lines_note)
    lines.append("per spot (true: median smooth angle): " + " ".join(
        f"{a}:{np.degrees(np.angle(np.mean(np.exp(1j * np.radians(sm[Y == a]))))) % 360:.0f}"
        for a in sorted(set(Y.tolist()))))
    return lines


def main():
    ap = argparse.ArgumentParser(description="Learned tap-direction model (double-tap tests).")
    ap.add_argument("--train", nargs="*", default=[], help="training tests, e.g. T062 T063")
    ap.add_argument("--test", nargs="*", default=[], help="test tests, e.g. T065")
    ap.add_argument("--loeo", nargs="*", default=[], help="leave-one-event-out within these tests")
    ap.add_argument("--skip", nargs="*", default=[], help="drop events, e.g. T062:1-3")
    args = ap.parse_args()
    skips = {}
    for s in args.skip:
        t, _, rng = s.partition(":")
        lo, _, hi = rng.partition("-")
        skips.setdefault(t.upper(), set()).update(range(int(lo), int(hi or lo) + 1))
    if args.train and args.test:
        Xt, Yt, _ = load_many(args.train, skips)
        Xs, Ys, Es = load_many(args.test, skips)
        m = make_model().fit(Xt, Yt)
        print(f"train {' '.join(args.train)} ({len(Yt)} taps) -> test {' '.join(args.test)}")
        for line in score(m, Xs, Ys, Es):
            print("  " + line)
        imp = sorted(zip(FEATURES, m.feature_importances_), key=lambda t: -t[1])
        print("  feature importance: " + ", ".join(f"{n} {v:.2f}" for n, v in imp))
    if args.loeo:
        X, Y, E = load_many(args.loeo, skips)
        P = np.zeros((len(Y), len(set(Y.tolist()))))
        classes = np.array(sorted(set(Y.tolist())))
        for g in dict.fromkeys(E):
            s = E == g
            m = make_model().fit(X[~s], Y[~s])
            idx = [int(np.flatnonzero(classes == c)[0]) for c in m.classes_]
            P[np.ix_(s, idx)] = m.predict_proba(X[s])

        class _Fixed:                                   # wrap the out-of-fold probabilities
            classes_ = classes
            def predict_proba(self, _X):
                return P
        print(f"leave-one-event-out within {' '.join(args.loeo)} ({len(Y)} taps)")
        for line in score(_Fixed(), X, Y, E):
            print("  " + line)


if __name__ == "__main__":
    main()

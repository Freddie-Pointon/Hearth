"""analysis/angle.py - tap direction from the three onset times (plane-wave TDOA). Added 3 Dec 2026.

Geometry: discs on an equilateral triangle, side SIDE_CM, centre at the origin.
Angle convention (WORKFLOW.md): 0 deg = from the triangle centre towards disc A, positive
anticlockwise viewed from above, so A 0, B 120, C 240 (layout confirmed 3 Dec 2026).

Model: the tap is far enough away (15 cm vs the 4.3 cm disc radius) to treat the wavefront as a
straight line. Disc i hears it at t_i = t0 - p_i . s, where p_i is the disc position and s the
slowness vector (points towards the tap, length 1 / wave speed). The two lags B-A and C-A give s
exactly (2 equations, 2 unknowns):
    angle = atan2(s_y, s_x)          - does not need the wave speed
    speed = 1 / |s|                  - sanity check only: a wild value means a bad onset
Uses onset_us_A/B/C from metrics v2 (already skew-corrected). Needs all three discs.

Triangle size (6 Dec 2026): a block tag side=10 sets the side in cm for that block (default 7.5,
so older tests are unchanged). The angle does not depend on the side; only the speed check does.

Double taps (6 Dec 2026): make_double() scores tap 1, tap 2 and their combination (circular mean)
from events.csv, plus how far apart the two taps' estimates are. A tap whose onsets spread over
more than MAX_SPREAD_US is skipped as a bad onset (a noise blip picked up before the tap: T058
had 4 such taps, 3-17 ms early on one disc).
"""
from __future__ import annotations

from pathlib import Path

import numpy as np

from . import common as cm

SIDE_CM = 7.5
DISC_DEG = {"A": 0.0, "B": 120.0, "C": 240.0}
DEFAULT_DIST_CM = 15.0
NEAR_DEG = 20.0                       # "within +/-20 deg" in the summary
MAX_SPREAD_US = 1500.0                # onsets further apart than this = bad onset, not scored

def _radius_m(side_cm: float) -> float:
    """Disc distance from the triangle centre, m (4.33 cm for a 7.5 cm side)."""
    return side_cm / np.sqrt(3) / 100.0


def _minv(side_cm: float) -> np.ndarray:
    r = _radius_m(side_cm)
    p = np.array([[r * np.cos(np.radians(DISC_DEG[c])), r * np.sin(np.radians(DISC_DEG[c]))]
                  for c in cm.CHANNELS])
    return np.linalg.inv(-np.array([p[1] - p[0], p[2] - p[0]]))


_R = _radius_m(SIDE_CM)


def side_from_tags(tags: str | None, default: float = SIDE_CM) -> float:
    """side=10 in a block's tags -> 10.0 (cm); otherwise the default."""
    for tok in (tags or "").split():
        k, _, v = tok.partition("=")
        if k == "side":
            try:
                return float(v.replace("cm", ""))
            except ValueError:
                pass
    return default


def estimate(on_a, on_b, on_c, side_cm: float = SIDE_CM) -> tuple[float, float]:
    """Onsets in us -> (angle in deg 0-360, wave speed in m/s). NaN if any onset is missing
    or all three are equal (no direction). side_cm only affects the speed."""
    t = np.array([on_a, on_b, on_c], dtype=float)
    if not np.all(np.isfinite(t)):
        return float("nan"), float("nan")
    s = _minv(side_cm) @ (np.array([t[1] - t[0], t[2] - t[0]]) * 1e-6)
    n = float(np.hypot(s[0], s[1]))
    if n == 0.0:
        return float("nan"), float("nan")
    return float(np.degrees(np.arctan2(s[1], s[0])) % 360.0), 1.0 / n


def ang_err(est: float, true: float) -> float:
    """Signed angle error, -180..180 (positive = estimate is anticlockwise of the truth)."""
    return (est - true + 180.0) % 360.0 - 180.0


def nearest_disc(angle: float) -> str:
    return min(DISC_DEG, key=lambda c: abs(ang_err(angle, DISC_DEG[c])))


def _rows(test_dir: Path) -> list[dict]:
    out = []
    for r in cm.read_manifest(cm.taps_path(test_dir)):
        if r.get("quality") != "ok" or r.get("flag", "") == "bad":
            continue
        side = side_from_tags(r.get("tags"))
        est, sp = tap_estimate([cm.fnum(r.get(f"onset_us_{c}")) for c in cm.CHANNELS], side)
        if not np.isfinite(est):
            continue
        true = cm.fnum(r.get("angle_deg"))
        dist = cm.fnum(r.get("dist_cm"))
        out.append({"block": r.get("block", ""), "est": est, "speed": sp, "side": side,
                    "true": true if np.isfinite(true) else None,
                    "dist": dist if np.isfinite(dist) else DEFAULT_DIST_CM})
    return out


def _circ_mean(angles) -> float:
    a = np.radians(np.asarray(angles, dtype=float))
    return float(np.degrees(np.arctan2(np.sin(a).mean(), np.cos(a).mean())) % 360.0)


def tap_estimate(onsets, side_cm: float = SIDE_CM) -> tuple[float, float]:
    """estimate() with the bad-onset gate."""
    t = np.array(onsets, dtype=float)
    if not np.all(np.isfinite(t)) or np.ptp(t) > MAX_SPREAD_US:
        return float("nan"), float("nan")
    return estimate(*t, side_cm=side_cm)


def make_double(test_dir: Path) -> list[str]:
    """Angle summary for a double-tap test (events.csv). Returns [] if nothing to score."""
    test_dir = Path(test_dir)
    p = test_dir / "events.csv"
    if not p.exists():
        return []
    ev = []
    for r in cm.read_manifest(p):
        if str(r.get("flag", "")).lower() == "bad" or int(r.get("fifo_overflow") or 0) \
                or int(r.get("ring_overrun") or 0):
            continue
        tags = cm.parse_tags(r.get("tags", ""))
        side = side_from_tags(r.get("tags"))
        true = cm.fnum(tags.get("angle"))
        dist = cm.fnum(tags.get("dist"))
        est = {}
        for k in (1, 2):
            if r.get(f"t{k}_quality") != "ok":
                continue
            e, _ = tap_estimate([cm.fnum(r.get(f"t{k}_onset_us_{c}")) for c in cm.CHANNELS], side)
            if np.isfinite(e):
                est[k] = e
        if not est:
            continue
        ev.append({"block": r.get("block", ""), "est": est, "comb": _circ_mean(list(est.values())),
                   "side": side, "true": true if np.isfinite(true) else None,
                   "dist": dist if np.isfinite(dist) else DEFAULT_DIST_CM})
    if not ev:
        return []
    fmt = lambda v: "-" if v is None else f"{v:.0f}"
    lines = ["angle per double tap (plane-wave, 0 = A, anticlockwise; B 120, C 240): "
             "tap1/tap2 -> combined"]
    blocks: dict[str, list[dict]] = {}
    for e in ev:
        blocks.setdefault(e["block"], []).append(e)
    for b, es in blocks.items():
        txt = " ".join(f"{fmt(e['est'].get(1))}/{fmt(e['est'].get(2))}->{e['comb']:.0f}" for e in es)
        if es[0]["true"] is not None:
            errs = [ang_err(e["comb"], e["true"]) for e in es]
            lines.append(f"  true {es[0]['true']:5.0f} | {txt} | combined err median {np.median(errs):+.0f}")
        else:
            lines.append(f"  block {b} (no angle tag) | {txt}")
    scored = [e for e in ev if e["true"] is not None]
    if scored:
        def score(vals):
            v = np.abs(np.array(vals))
            return f"median |err| {np.median(v):.0f} deg, within +/-{NEAR_DEG:.0f} {int(np.sum(v <= NEAR_DEG))}/{v.size}"
        e1 = [ang_err(e["est"][1], e["true"]) for e in scored if 1 in e["est"]]
        e2 = [ang_err(e["est"][2], e["true"]) for e in scored if 2 in e["est"]]
        ec = [ang_err(e["comb"], e["true"]) for e in scored]
        sector = sum(nearest_disc(e["comb"]) == nearest_disc(e["true"]) for e in scored)
        if e1:
            lines.append(f"  tap 1 alone: {score(e1)}")
        if e2:
            lines.append(f"  tap 2 alone: {score(e2)}")
        lines.append(f"  combined: {score(ec)} | right nearest-disc sector {sector}/{len(scored)}")
    both = [abs(ang_err(e["est"][1], e["est"][2])) for e in ev if 1 in e["est"] and 2 in e["est"]]
    if both:
        lines.append(f"  tap 1 vs tap 2 disagreement: median {np.median(both):.0f} deg, max {max(both):.0f} "
                     f"({len(both)} events with both taps scored)")
    _plot(test_dir, [{"est": e["comb"], "true": e["true"], "dist": e["dist"], "side": e["side"]} for e in ev])
    return lines


def make(test_dir: Path) -> list[str]:
    """Summary lines + angles.png for a test with all three discs. Returns [] if nothing to score."""
    test_dir = Path(test_dir)
    rows = _rows(test_dir)
    if not rows:
        return []
    lines = ["angle (plane-wave, 0 = A, anticlockwise; B 120, C 240):"]
    blocks: dict[str, list[dict]] = {}
    for r in rows:
        blocks.setdefault(r["block"], []).append(r)
    for b, rs in blocks.items():
        est = " ".join(f"{r['est']:.0f}" for r in rs)
        sp = np.median([r["speed"] for r in rs])
        if rs[0]["true"] is not None:
            errs = [ang_err(r["est"], r["true"]) for r in rs]
            lines.append(f"  true {rs[0]['true']:5.0f} | est {est} | err median {np.median(errs):+.0f}, "
                         f"max |err| {max(abs(e) for e in errs):.0f} | speed median {sp:.0f} m/s")
        else:
            lines.append(f"  block {b} (no angle tag) | est {est} | speed median {sp:.0f} m/s")
    scored = [r for r in rows if r["true"] is not None]
    if scored:
        errs = np.array([ang_err(r["est"], r["true"]) for r in scored])
        n = len(errs)
        within = int(np.sum(np.abs(errs) <= NEAR_DEG))
        sector = sum(nearest_disc(r["est"]) == nearest_disc(r["true"]) for r in scored)
        lines.append(f"  overall: {n} taps | median |err| {np.median(np.abs(errs)):.0f} deg | "
                     f"within +/-{NEAR_DEG:.0f} deg {within}/{n} | right nearest-disc sector {sector}/{n}")
    _plot(test_dir, rows)
    return lines


def _plot(test_dir: Path, rows: list[dict]) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import plotstyle
    plotstyle.apply()

    scored = [r for r in rows if r["true"] is not None]
    fig = plt.figure(figsize=(11, 5) if scored else (5.5, 5))
    ax = fig.add_subplot(1, 2 if scored else 1, 1, projection="polar")
    rd = _radius_m(rows[0].get("side", SIDE_CM)) * 100.0
    for c, deg in DISC_DEG.items():
        ax.plot(np.radians(deg), rd, "o", ms=10, color=plotstyle.CHARCOAL)
        ax.annotate(c, (np.radians(deg), rd), textcoords="offset points", xytext=(8, 6),
                    color=plotstyle.CHARCOAL, fontweight="bold")
    trues = sorted({(r["true"], r["dist"]) for r in scored})
    for t, d in trues:
        ax.plot([np.radians(t)] * 2, [0, d], color=plotstyle.GREY, lw=0.8, ls="--")
        ax.plot(np.radians(t), d, "x", ms=9, mew=2, color=plotstyle.GREY)
    ax.plot([np.radians(r["est"]) for r in rows], [r["dist"] for r in rows], "o", ms=6,
            color=plotstyle.PINK, alpha=0.8, label="estimate")
    if trues:
        ax.plot([], [], "x", color=plotstyle.GREY, mew=2, label="tap spot")
    ax.set_rmax(max(r["dist"] for r in rows) * 1.15)
    ax.set_rticks([])
    ax.set_title("Estimated tap direction (viewed from above)")
    ax.legend(loc="lower left", bbox_to_anchor=(-0.1, -0.12))

    if scored:
        ax2 = fig.add_subplot(1, 2, 2)
        t = [r["true"] for r in scored]
        e = [ang_err(r["est"], r["true"]) for r in scored]
        ax2.axhline(0, color=plotstyle.GREY, lw=1)
        for y in (-NEAR_DEG, NEAR_DEG):
            ax2.axhline(y, color=plotstyle.GREY, lw=0.8, ls="--")
        ax2.plot(t, e, "o", color=plotstyle.PINK, alpha=0.8)
        ax2.set(xlabel="tap spot angle (deg)", ylabel="estimate - spot (deg)", xlim=(-20, 360),
                title="Angle error per tap")
        ax2.set_xticks(range(0, 361, 40))
        ax2.grid(True)
    fig.tight_layout()
    fig.savefig(test_dir / "angles.png")
    plt.close(fig)

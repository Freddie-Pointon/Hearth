"""analysis/label_check.py - T001 label check: protocol + analysis.

Question: is each disc wired to the channel it is labelled as
(A = pin 31 / GP26, B = pin 32 / GP27, C = pin 34 / GP28)? Also the dry run of the whole loop.

Verdict: FIRST ARRIVAL only - the vibration reaches the nearest disc first, and arrival order is
what localisation will use. Reported for information (not judged):
  * early amplitude  - largest |deviation| in the 1 ms after the first arrival
  * whole-burst peak - largest |deviation| in the whole 40 ms, normalised per channel

Revision note (14 Nov, after the first T001 analysis): the original second criterion
(normalised whole-burst peak) was dropped. T001's data showed the 40 ms peak is set by the desk
ringing as a whole (C's median peak was 64 mV whether the tap was beside A or C), so it does not
measure proximity. The quiet window was also moved to the first 3 ms of the burst (see common.py).
"""
from __future__ import annotations

from pathlib import Path

import numpy as np

from . import common as cm

NAME = "label_check"
CH = cm.CHANNELS
MIN_FRACTION = 0.8          # >= 8 of 10 good taps
MIN_TAPS = 5                # fewer good taps than this in a block -> no verdict for that block

PROTOCOL = {
    "title": "Label check - dry run of the whole loop",
    "aim": ("Dry run of the full test loop (capture -> observations -> entry -> workbook), and a "
            "check that each disc is wired to the channel it is labelled as: A = pin 31 (GP26), "
            "B = pin 32 (GP27), C = pin 34 (GP28)."),
    "procedure": [
        "3 blocks, one per disc, tagged near=A, near=B, near=C (strength=firm). The suggested tag is "
        "offered at each block - just press Enter.",
        "Per block: 10 firm fingertip taps ~1 cm outside that disc's outer edge, on the line from the "
        "triangle centre through the disc (i.e. just outside the triangle).",
        "Each block arms 10 times automatically: tap ONCE per 'ARMED' and watch the line that "
        "follows (OK = the disc you tapped beside reacted first). The script waits ~1 s between "
        "taps so the desk settles.",
        "Hands off the cables. If a tap goes wrong (lands on the tape, cable moved), remember its "
        "number and flag it with x after the block (flagged captures are kept but excluded).",
    ],
    "pass_criteria": [
        "Per block, the tapped disc's channel responds FIRST (earliest onset) in >= 80 % of the good "
        "taps (good = not flagged and quality ok), with >= 5 good taps per block.",
        "PASS = all three blocks. Early amplitude and whole-burst peak are reported for information only.",
    ],
    "watch_for": [
        "tape lifting or a disc shifting",
        "leads brushed or pulled during a tap",
        "tap landing on the tape instead of the desk",
        "desk knocked, people walking past, chair moved",
    ],
    "blocks": ["near=A strength=firm", "near=B strength=firm", "near=C strength=firm"],
    "taps_per_block": 10,
    "rearm_delay_s": 1.0,
    "capture": {"pre_ms": 10, "post_ms": 40, "thr_mv": 45},
}
EXTRA_COLUMNS = ["near"]


def _matrix(near, winners):
    mat = np.zeros((3, 3), int)
    for n, w in zip(near, winners):
        if n in CH and w in CH:
            mat[CH.index(n), CH.index(w)] += 1
    return mat


def analyse(test_dir: Path) -> dict:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import plotstyle
    plotstyle.apply()

    test_dir = Path(test_dir)
    fig_dir = test_dir / "figures"
    fig_dir.mkdir(exist_ok=True)
    for old in fig_dir.glob("*.png"):          # figures are regenerated from scratch
        old.unlink()

    rows = cm.recompute_manifest(test_dir, EXTRA_COLUMNS)
    flagged = [r for r in rows if str(r.get("flag", "")).strip().lower() == "bad"]
    poor = [r for r in rows if r not in flagged and r.get("quality") != "ok"]
    good = [r for r in rows if r not in flagged and r.get("quality") == "ok"]
    res = {"test": NAME, "n_captures": len(rows), "n_good": len(good), "n_flagged": len(flagged),
           "n_excluded_quality": len(poor),
           "excluded": [{"capture_id": int(r["capture_id"]), "reason": r.get("quality") or "flagged"}
                        for r in flagged + poor],
           "figures": []}
    if not good:
        res.update(status="info", headline="No good captures - nothing to analyse.", summary_lines=[])
        return res

    near = [str(r.get("near") or cm.parse_tags(r.get("tags", "")).get("near", "")).upper() for r in good]
    f = lambda key: np.array([[cm.fnum(r[f"{key}_{c}"]) for c in CH] for r in good])
    peaks, early, noise, onset = f("peak_mV"), f("early_mV"), f("noise_mV"), f("onset_us")
    sens = np.nanmedian(peaks, axis=0)
    first = [r.get("first_ch", "") for r in good]
    early_win = [CH[int(np.nanargmax(e))] if np.isfinite(e).any() else "" for e in early]
    norm_win = [CH[int(np.nanargmax(p / sens))] for p in peaks]
    m_first, m_early, m_norm = _matrix(near, first), _matrix(near, early_win), _matrix(near, norm_win)

    blocks = {}
    for bi, X in enumerate(CH):
        idx = [i for i, v in enumerate(near) if v == X]
        n = len(idx)
        enough = n >= MIN_TAPS
        ok = enough and m_first[bi, bi] >= MIN_FRACTION * n
        rel = onset[idx] - np.nanmin(onset[idx], axis=1, keepdims=True) if n else None
        blocks[X] = {
            "n_good": n, "enough_taps": enough,
            "first_matches": int(m_first[bi, bi]),
            "first_counts": dict(zip(CH, m_first[bi].tolist())),
            "early_amp_matches": int(m_early[bi, bi]),
            "norm_peak_matches": int(m_norm[bi, bi]),
            "pass": bool(ok),
            "median_arrival_after_first_us": dict(zip(CH, np.nanmedian(rel, axis=0).round(0).tolist())) if n else None,
            "median_early_mV": dict(zip(CH, np.nanmedian(early[idx], axis=0).round(1).tolist())) if n else None,
            "median_peak_mV": dict(zip(CH, np.nanmedian(peaks[idx], axis=0).round(1).tolist())) if n else None,
        }

    all_enough = all(b["enough_taps"] for b in blocks.values())
    status = ("pass" if all(b["pass"] for b in blocks.values()) else "fail") if all_enough else "partial"
    n_tot = sum(b["n_good"] for b in blocks.values())
    k_first = sum(b["first_matches"] for b in blocks.values())
    k_early = sum(b["early_amp_matches"] for b in blocks.values())
    per = ", ".join(f"{X} {b['first_matches']}/{b['n_good']}" for X, b in blocks.items())
    excl = f"; {len(poor) + len(flagged)} of {len(rows)} captures excluded" if (poor or flagged) else ""
    if status == "pass":
        headline = f"Labels correct - tapped disc responded first in {k_first}/{n_tot} good taps ({per}){excl}"
    else:
        odd = [f"taps near {X} respond first on {CH[int(np.argmax(m_first[CH.index(X)]))]}"
               for X, b in blocks.items() if b["n_good"] and m_first[CH.index(X)].argmax() != CH.index(X)]
        headline = (f"Label check {status.upper()} - first arrival {k_first}/{n_tot} ({per})"
                    + (f"; {', '.join(odd)}" if odd else "") + excl)

    # ---- figure 1: the three matrices ----------------------------------------------------
    fig, axs = plt.subplots(1, 3, figsize=(13, 4.2))
    for ax, mat, ttl in zip(axs, (m_first, m_early, m_norm),
                            ("First arrival (verdict)", "Largest early amplitude\n(first 1 ms, info)",
                             "Largest whole-burst peak,\nnormalised (info)")):
        vmax = max(1, int(mat.max()))
        ax.imshow(mat, cmap=plotstyle.pink_cmap(), vmin=0, vmax=vmax)
        for r in range(3):
            for c in range(3):
                ax.text(c, r, str(mat[r, c]), ha="center", va="center", fontsize=13,
                        fontweight="bold" if r == c else "normal",
                        color="white" if mat[r, c] > 0.6 * vmax else plotstyle.CHARCOAL)
        ax.set_xticks(range(3), [f"ch {c}" for c in CH])
        ax.set_yticks(range(3), [f"tap near {c}" for c in CH])
        ax.set_title(ttl)
    fig.tight_layout()
    fig.savefig(fig_dir / "label_matrix.png")
    plt.close(fig)
    res["figures"].append({"file": "figures/label_matrix.png",
                           "caption": "Which channel won, per tapped disc (rows) - good taps only. Correct "
                                      "wiring puts the counts on the diagonal. Left: first arrival (the "
                                      "verdict). Middle: largest amplitude in the first 1 ms after arrival. "
                                      "Right: largest whole-burst peak, normalised per channel."})

    # ---- figure 2: arrival times relative to the first channel ------------------------------
    fig, ax = plt.subplots(figsize=(9, 4))
    rng = np.random.default_rng(1)
    for bi, X in enumerate(CH):
        idx = [i for i, v in enumerate(near) if v == X]
        if not idx:
            continue
        rel = onset[idx] - np.nanmin(onset[idx], axis=1, keepdims=True)
        for ci, c in enumerate(CH):
            x = bi + (ci - 1) * 0.22 + rng.uniform(-0.05, 0.05, len(idx))
            ax.scatter(x, rel[:, ci], s=22, color=plotstyle.CHANNEL_COLORS[c],
                       label=f"ch {c}" if bi == 0 else None, zorder=3)
    ax.set_xticks(range(3), [f"tap near {X}" for X in CH])
    ax.set(ylabel="arrival after first channel (us)", title="Arrival order per tapped disc (good taps)")
    ax.legend()
    ax.grid(True, axis="y")
    fig.tight_layout()
    fig.savefig(fig_dir / "arrival_order.png")
    plt.close(fig)
    res["figures"].append({"file": "figures/arrival_order.png",
                           "caption": "Onset of each channel relative to the first channel to respond, "
                                      "per tapped disc. The tapped disc should sit at 0 us; the others "
                                      "follow by a few hundred us (simple threshold onsets)."})

    # ---- figure 3: typical burst per block ---------------------------------------------------
    fig, axs = plt.subplots(3, 1, figsize=(10, 9), sharex=True)
    for bi, X in enumerate(CH):
        idx = [i for i, v in enumerate(near) if v == X]
        ax = axs[bi]
        if not idx:
            ax.set_title(f"Tap near {X}: no good captures")
            continue
        j = idx[int(np.argsort(early[idx, bi])[len(idx) // 2])]
        cid = int(good[j]["capture_id"])
        cap = cm.load_capture(test_dir / "data" / f"cap_{cid:04d}.npz")
        cm.plot_burst(ax, cap, -6, 12, title=f"Tap near {X} - typical tap (cap_{cid:04d})", legend=(bi == 0))
        if bi < 2:
            ax.set_xlabel("")
    fig.tight_layout()
    fig.savefig(fig_dir / "example_bursts.png")
    plt.close(fig)
    res["figures"].append({"file": "figures/example_bursts.png",
                           "caption": "Typical burst for each tapped disc (median early amplitude), -6 to "
                                      "+12 ms around the 45 mV trigger, skew-corrected. The tap starts "
                                      "several ms before the trigger fires."})

    # ---- figure 4: an excluded capture (if any) ----------------------------------------------------
    if poor:
        r = poor[0]
        cid = int(r["capture_id"])
        cap = cm.load_capture(test_dir / "data" / f"cap_{cid:04d}.npz")
        fig, ax = plt.subplots(figsize=(10, 3.6))
        cm.plot_burst(ax, cap, -10, 40, title=f"Excluded capture cap_{cid:04d} ({r.get('quality')})")
        ax.axvspan(-10, -10 + cm.QUIET_MS, color=plotstyle.LIGHT_PINK, alpha=0.35, lw=0, label="quiet window")
        ax.legend(loc="upper right")
        fig.tight_layout()
        fig.savefig(fig_dir / "excluded_example.png")
        plt.close(fig)
        res["figures"].append({"file": "figures/excluded_example.png",
                               "caption": f"Example of an excluded capture (cap_{cid:04d}): the signal is "
                                          "already moving in the quiet window (shaded), so no reliable "
                                          "baseline or onset exists."})

    excl_txt = ", ".join(f"cap_{e['capture_id']:04d} {e['reason']}" for e in res["excluded"]) or "none"
    summary = [f"verdict = first arrival; good taps {len(good)}/{len(rows)} (excluded: {excl_txt})"]
    for X, b in blocks.items():
        arr = b["median_arrival_after_first_us"] or {}
        summary.append(f"near {X}: first {b['first_matches']}/{b['n_good']}, early amp "
                       f"{b['early_amp_matches']}/{b['n_good']}, whole-burst norm peak "
                       f"{b['norm_peak_matches']}/{b['n_good']}; median arrival after first (us) "
                       + " ".join(f"{c} {v:.0f}" for c, v in arr.items()) + f" -> {'PASS' if b['pass'] else 'no'}")
    summary.append("median whole-burst peak mV " + " ".join(f"{c} {v:.0f}" for c, v in zip(CH, sens))
                   + " (A:B:C " + ":".join(f"{v:.2f}" for v in sens / sens[0]) + ")")
    summary.append("median quiet-window noise mV " + " ".join(f"{c} {v:.1f}" for c, v in zip(CH, np.nanmedian(noise, axis=0))))

    res.update({
        "status": status, "headline": headline,
        "criteria": {"verdict": "first arrival", "min_fraction": MIN_FRACTION, "min_taps_per_block": MIN_TAPS},
        "blocks": blocks,
        "early_amp_matches_total": k_early,
        "sensitivity_median_peak_mV": dict(zip(CH, sens.round(1).tolist())),
        "sensitivity_rel_to_A": dict(zip(CH, (sens / sens[0]).round(3).tolist())),
        "noise_mV_median": dict(zip(CH, np.nanmedian(noise, axis=0).round(2).tolist())),
        "matrices": {"first": m_first.tolist(), "early_amp": m_early.tolist(), "norm_peak": m_norm.tolist()},
        "summary_lines": summary,
    })
    return res

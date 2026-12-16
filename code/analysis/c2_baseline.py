"""analysis/c2_baseline.py - T002: baseline of config C2 and the gain decision.

Questions:
  1. Balance - after swapping disc C and re-taping, do the three discs respond equally?
     Measure: each disc's EARLY amplitude (first 1 ms after arrival) when tapped beside it.
     Target: largest / smallest <= 1.15.
  2. Pre-trigger - does 20 ms catch the whole start of every tap? Target: <= 1 capture excluded
     as not_quiet.
  3. Gain (information, decided in the entry):
       G_max = 1500 mV / largest whole-burst peak (stay ~150 mV inside the 1.65 V swing)
       G_min = 200 mV / median light-tap peak at 15 cm (light taps lifted to ~10x the ~20 mV
               noise excursions; assumes the noise is mostly the ADC's, which gain doesn't scale)
"""
from __future__ import annotations

from pathlib import Path

import numpy as np

from . import common as cm

NAME = "c2_baseline"
CH = cm.CHANNELS
SWING_MV = 1500.0
TARGET_LIGHT_MV = 200.0
BALANCE_MAX = 1.15
GAINS = (1, 5, 11)

PROTOCOL = {
    "title": "C2 baseline - sensor balance and gain sizing",
    "aim": ("After swapping disc C and re-taping all three (config C2): check the discs respond equally, "
            "check the 20 ms pre-trigger catches the whole tap, and measure the largest and smallest "
            "realistic taps to size the op-amp gain (built Monday as C3)."),
    "procedure": [
        "Blocks 1-3: 5 FIRM taps ~1 cm outside disc A, then B, then C (as in T001).",
        "Block 4: 10 FIRM taps 15 cm from the triangle centre, in the direction of disc A.",
        "Block 5: 10 FIRM taps 30 cm from the centre, same direction.",
        "Block 6: 10 LIGHT taps 15 cm from the centre, same direction - your lightest realistic tap.",
        "Tap once per ARMED. If a tap doesn't trigger, just tap again, and say roughly how many "
        "were missed at the end of that block.",
    ],
    "pass_criteria": [
        f"Balance: each disc's early amplitude when tapped beside it, largest / smallest <= {BALANCE_MAX}.",
        "Pre-trigger: at most 1 capture excluded as not_quiet.",
        "Gain range (G_min to G_max) is reported for information and decided in the entry.",
    ],
    "watch_for": ["missed (untriggered) taps - count them", "cables moving", "desk knocked"],
    "blocks": [["near=A strength=firm", 5], ["near=B strength=firm", 5], ["near=C strength=firm", 5],
               ["angle=0 dist=15 strength=firm", 10], ["angle=0 dist=30 strength=firm", 10],
               ["angle=0 dist=15 strength=light", 10]],
    "taps_per_block": 10,
    "rearm_delay_s": 1.0,
    "capture": {"pre_ms": 20, "post_ms": 30, "thr_mv": 30},
}
EXTRA_COLUMNS = ["near"]


def _label(r):
    t = cm.parse_tags(r.get("tags", ""))
    if t.get("near"):
        return f"beside {t['near'].upper()}"
    return f"{t.get('strength', '?')} {t.get('dist', '?')} cm"


def analyse(test_dir: Path) -> dict:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import plotstyle
    plotstyle.apply()

    test_dir = Path(test_dir)
    fig_dir = test_dir / "figures"
    fig_dir.mkdir(exist_ok=True)
    for old in fig_dir.glob("*.png"):
        old.unlink()

    rows = cm.recompute_manifest(test_dir, EXTRA_COLUMNS)
    flagged = [r for r in rows if str(r.get("flag", "")).strip().lower() == "bad"]
    poor = [r for r in rows if r not in flagged and r.get("quality") != "ok"]
    good = [r for r in rows if r not in flagged and r.get("quality") == "ok"]
    res = {"test": NAME, "n_captures": len(rows), "n_good": len(good), "n_flagged": len(flagged),
           "n_excluded_quality": len(poor),
           "excluded": [{"capture_id": int(r["capture_id"]), "reason": r.get("quality") or "flagged"}
                        for r in flagged + poor], "figures": []}
    if not good:
        res.update(status="info", headline="No good captures.", summary_lines=[])
        return res

    num = lambda r, k: cm.fnum(r[k])
    order = ["beside A", "beside B", "beside C", "firm 15 cm", "firm 30 cm", "light 15 cm"]
    groups = {g: [r for r in good if _label(r) == g] for g in order}
    groups = {g: v for g, v in groups.items() if v}

    # 1. balance: own-disc early amplitude
    own = {c: np.array([num(r, f"early_mV_{c}") for r in groups.get(f"beside {c}", [])]) for c in CH}
    own_med = {c: float(np.nanmedian(v)) if v.size else float("nan") for c, v in own.items()}
    vals = np.array([v for v in own_med.values() if np.isfinite(v)])
    balance = float(vals.max() / vals.min()) if vals.size == 3 else float("nan")
    first_ok = {c: (sum(r.get("first_ch") == c for r in groups.get(f"beside {c}", [])),
                    len(groups.get(f"beside {c}", []))) for c in CH}

    # 2. pre-trigger: how far before the trigger taps start
    leads = np.array([-np.nanmin([num(r, f"onset_us_{c}") for c in CH]) / 1000 for r in good])
    pre_avail = 20.0 - cm.QUIET_MS

    # 3. gain: per capture, largest whole-burst peak over the three channels
    pk = {g: np.array([max(num(r, f"peak_mV_{c}") for c in CH) for r in v]) for g, v in groups.items()}
    all_pk = np.concatenate(list(pk.values()))
    p_max = float(np.nanmax(all_pk))
    g_max = SWING_MV / p_max
    light = pk.get("light 15 cm")
    light_med = float(np.nanmedian(light)) if light is not None else float("nan")
    g_min = TARGET_LIGHT_MV / light_med if np.isfinite(light_med) else float("nan")
    gain_table = [{"G": G, "taps_clipping": int(np.sum(all_pk * G > SWING_MV)), "of": int(all_pk.size),
                   "light_15cm_median_mV": round(light_med * G, 0) if np.isfinite(light_med) else None}
                  for G in GAINS]
    group_stats = {g: {"n": int(v.size), "median_peak_mV": round(float(np.nanmedian(v)), 1),
                       "max_peak_mV": round(float(np.nanmax(v)), 1)} for g, v in pk.items()}

    ok_bal = np.isfinite(balance) and balance <= BALANCE_MAX
    ok_pre = len(poor) <= 1
    status = "pass" if (ok_bal and ok_pre) else "fail"
    headline = (f"Balance {balance:.2f} (target <= {BALANCE_MAX}); {len(poor)} not_quiet; "
                f"gain window G_min {g_min:.1f} to G_max {g_max:.1f}")

    # ---- figure 1: balance -------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(6.5, 4))
    for i, c in enumerate(CH):
        v = own[c]
        if v.size:
            ax.bar(i, np.nanmedian(v), 0.6, color=plotstyle.CHANNEL_COLORS[c],
                   yerr=[[np.nanmedian(v) - np.nanpercentile(v, 25)], [np.nanpercentile(v, 75) - np.nanmedian(v)]],
                   capsize=4)
    ax.set_xticks(range(3), [f"disc {c}\n(tapped beside it)" for c in CH])
    ax.set(ylabel="early amplitude (mV)", title=f"Sensor balance: largest / smallest = {balance:.2f}")
    ax.grid(True, axis="y")
    fig.tight_layout()
    fig.savefig(fig_dir / "balance.png")
    plt.close(fig)
    res["figures"].append({"file": "figures/balance.png",
                           "caption": "Each disc's early amplitude (first 1 ms after arrival) when tapped "
                                      "beside it, median and IQR. Equal bars = balanced sensors."})

    # ---- figure 2: amplitudes vs gain limits ---------------------------------------------------
    fig, ax = plt.subplots(figsize=(9, 4.5))
    names = list(pk.keys())
    for i, g in enumerate(names):
        x = i + np.random.default_rng(i).uniform(-0.12, 0.12, pk[g].size)
        ax.scatter(x, pk[g], s=22, color=plotstyle.PINK if "light" not in g else plotstyle.CHARCOAL, zorder=3)
    for G, ls in ((5, "--"), (11, ":")):
        ax.axhline(SWING_MV / G, color=plotstyle.SLATE, ls=ls, lw=1, label=f"clips at G = {G} ({SWING_MV / G:.0f} mV)")
    ax.axhline(30, color=plotstyle.GREY, lw=1, label="trigger 30 mV")
    ax.axhline(19, color=plotstyle.LIGHT_PINK, lw=1, label="noise max (C2 diag) ~19 mV")
    ax.set_yscale("log")
    ax.set_xticks(range(len(names)), names)
    ax.set(ylabel="largest peak over A, B, C (mV, at G = 1)", title="Tap size vs gain limits")
    ax.legend(fontsize=9, loc="upper right")
    ax.grid(True, axis="y", which="both")
    fig.tight_layout()
    fig.savefig(fig_dir / "gain_window.png")
    plt.close(fig)
    res["figures"].append({"file": "figures/gain_window.png",
                           "caption": "Largest whole-burst peak of every good tap at G = 1, per block (log "
                                      "scale). Dashed/dotted lines: the peak that would clip at G = 5 and "
                                      "G = 11."})

    # ---- figure 3: how early taps start --------------------------------------------------------
    fig, ax = plt.subplots(figsize=(7, 3.6))
    ax.hist(leads, bins=20, color=plotstyle.PINK)
    ax.axvline(pre_avail, color=plotstyle.CHARCOAL, ls="--", lw=1, label=f"usable pre-trigger ({pre_avail:.0f} ms)")
    ax.set(xlabel="tap start before trigger (ms)", ylabel="taps", title="How early taps start")
    ax.legend()
    fig.tight_layout()
    fig.savefig(fig_dir / "pretrigger.png")
    plt.close(fig)
    res["figures"].append({"file": "figures/pretrigger.png",
                           "caption": "Time from the first onset to the 30 mV trigger, all good taps. "
                                      "Must stay inside the usable pre-trigger (20 ms minus 3 ms quiet window)."})

    excl_txt = ", ".join(f"cap_{e['capture_id']:04d} {e['reason']}" for e in res["excluded"]) or "none"
    summary = [f"good taps {len(good)}/{len(rows)} (excluded: {excl_txt})",
               "balance (own-disc early amp, median mV) " + " ".join(f"{c} {own_med[c]:.1f}" for c in CH)
               + f" -> ratio {balance:.2f} ({'PASS' if ok_bal else 'no'})",
               "first arrival beside own disc " + ", ".join(f"{c} {k}/{n}" for c, (k, n) in first_ok.items()),
               f"tap start before trigger: median {np.nanmedian(leads):.1f} ms, max {np.nanmax(leads):.1f} ms "
               f"(usable {pre_avail:.0f} ms) -> {'PASS' if ok_pre else 'no'}",
               "peak per block (median / max mV) " + "; ".join(f"{g} {s['median_peak_mV']:.0f}/{s['max_peak_mV']:.0f}"
                                                            for g, s in group_stats.items()),
               f"gain window: G_max {g_max:.1f} (largest peak {p_max:.0f} mV), G_min {g_min:.1f} "
               f"(light 15 cm median {light_med:.0f} mV)",
               "at G: " + "; ".join(f"G={t['G']} clips {t['taps_clipping']}/{t['of']}, light 15 cm ~{t['light_15cm_median_mV']} mV"
                                   for t in gain_table)]

    res.update({
        "status": status, "headline": headline,
        "balance_ratio": round(balance, 3), "own_disc_early_mV": own_med,
        "first_arrival_beside_own": {c: f"{k}/{n}" for c, (k, n) in first_ok.items()},
        "tap_start_before_trigger_ms": {"median": float(np.nanmedian(leads)), "max": float(np.nanmax(leads)),
                                        "usable": pre_avail},
        "peaks_by_block": group_stats, "largest_peak_mV": p_max,
        "gain": {"G_max": round(g_max, 2), "G_min": round(g_min, 2), "table": gain_table,
                 "assumptions": f"usable swing {SWING_MV:.0f} mV; light taps target {TARGET_LIGHT_MV:.0f} mV"},
        "summary_lines": summary,
    })
    return res

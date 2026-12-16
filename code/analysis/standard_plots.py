"""analysis/standard_plots.py - the same plots and summary for every test.

    make(test_dir) -> list of summary lines

Recomputes every tap's metrics from the raw data (current definitions in common.py), then
writes into the test folder:
    waveforms.png   one typical tap per block (-6 to +12 ms around the trigger)
    arrival.png     per block: when each disc starts, relative to the first one
    amplitudes.png  per block: median peak (whole tap) and early amplitude (first 1 ms) per disc
    info.md         settings header (written by tap.py) + this summary, refreshed each time
"""
from __future__ import annotations

from pathlib import Path

import numpy as np

from . import common as cm

CH = cm.CHANNELS


def _blocks(rows):
    """Ordered list of (block label, rows) - label is the block's tag text."""
    out = {}
    for r in rows:
        key = (int(r.get("block") or 0), r.get("tags", ""))
        out.setdefault(key, []).append(r)
    return [(f"{t}" if t else f"block {b}", v) for (b, t), v in sorted(out.items())]


def make(test_dir: Path, discs: str | None = None) -> list[str]:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import plotstyle
    plotstyle.apply()

    test_dir = Path(test_dir)
    if discs:                                    # --replot ... --discs AB: record it in info.md
        cm.set_test_discs(test_dir, discs)
    rows = cm.recompute_manifest(test_dir, ["near"])
    good = [r for r in rows if r.get("quality") == "ok" and str(r.get("flag", "")).lower() != "bad"]
    blocks = _blocks(good)
    n_bad = len(rows) - len(good)
    why = {q: sum(r.get("quality") == q for r in rows) for q in ("not_quiet", "no_onset")}
    n_flag = sum(r.get("quality") == "ok" and str(r.get("flag", "")).lower() == "bad" for r in rows)
    lines = [f"{len(rows)} taps, {len(good)} good (metrics v2: <15 kHz, shared onset threshold, "
             f"discs {cm.test_discs(test_dir)})"
             + (f" | excluded: {why['not_quiet']} not quiet at the start, {why['no_onset']} no onset, "
                f"{n_flag} flagged bad" if n_bad else "")]
    if not blocks:
        _write_summary(test_dir, lines)
        return lines

    f = lambda rs, key: np.array([[cm.fnum(r[f"{key}_{c}"]) for c in CH] for r in rs])

    # ---- summary lines ---------------------------------------------------------------
    for label, rs in blocks:
        firsts = [r.get("first_ch", "") for r in rs]
        pk, er = f(rs, "peak_mV"), f(rs, "early_mV")
        lines.append(f"{label}: n={len(rs)} | first " + " ".join(f"{c}{firsts.count(c)}" for c in CH)
                     + " | peak mV " + "/".join(f"{v:.0f}" for v in np.nanmedian(pk, axis=0))
                     + " | early mV " + "/".join(f"{v:.0f}" for v in np.nanmedian(er, axis=0)))
    noise = np.nanmedian(f(good, "noise_mV"), axis=0)
    noise_raw = np.nanmedian(f(good, "noise_raw_mV"), axis=0)
    lines.append("noise (rms, quiet window) mV <15 kHz " + "/".join(f"{v:.1f}" for v in noise)
                 + " | raw " + "/".join(f"{v:.1f}" for v in noise_raw) + "  [A/B/C]")

    # ---- waveforms ----------------------------------------------------------------------
    n = len(blocks)
    fig, axs = plt.subplots(n, 1, figsize=(10, 2.6 * n + 0.6), sharex=True, squeeze=False)
    for i, (label, rs) in enumerate(blocks):
        pk = np.nanmax(f(rs, "peak_mV"), axis=1)
        r = rs[int(np.argsort(pk)[len(rs) // 2])]
        cap = cm.load_capture(test_dir / "data" / f"cap_{int(r['capture_id']):04d}.npz")
        cm.plot_burst(axs[i, 0], cap, -6, 12, title=f"{label}  (typical tap: cap_{int(r['capture_id']):04d})",
                      legend=(i == 0))
        if i < n - 1:
            axs[i, 0].set_xlabel("")
    fig.tight_layout()
    fig.savefig(test_dir / "waveforms.png")
    plt.close(fig)

    # ---- arrival order --------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(max(6, 1.8 * n + 2), 4))
    rng = np.random.default_rng(1)
    for i, (label, rs) in enumerate(blocks):
        on = f(rs, "onset_us")
        rel = on - np.nanmin(on, axis=1, keepdims=True)
        for ci, c in enumerate(CH):
            x = i + (ci - 1) * 0.22 + rng.uniform(-0.05, 0.05, len(rs))
            ax.scatter(x, rel[:, ci], s=20, color=plotstyle.CHANNEL_COLORS[c],
                       label=f"disc {c}" if i == 0 else None, zorder=3)
    ax.set_xticks(range(n), [l.replace(" ", "\n") for l, _ in blocks], fontsize=9)
    ax.set(ylabel="starts after the first disc (us)", title="Which disc starts first (0 = first)")
    ax.legend()
    ax.grid(True, axis="y")
    fig.tight_layout()
    fig.savefig(test_dir / "arrival.png")
    plt.close(fig)

    # ---- amplitudes ---------------------------------------------------------------------------
    fig, axs = plt.subplots(1, 2, figsize=(max(9, 2.4 * n + 3), 4), sharey=False)
    w = 0.26
    for ax, key, ttl in ((axs[0], "peak_mV", "Peak (whole tap)"), (axs[1], "early_mV", "Early amplitude (first 1 ms)")):
        for ci, c in enumerate(CH):
            med = [np.nanmedian(f(rs, key)[:, ci]) for _, rs in blocks]
            ax.bar(np.arange(n) + (ci - 1) * w, med, w, color=plotstyle.CHANNEL_COLORS[c], label=f"disc {c}")
        ax.set_xticks(range(n), [l.replace(" ", "\n") for l, _ in blocks], fontsize=9)
        ax.set(ylabel="mV (median)", title=ttl)
        ax.grid(True, axis="y")
    axs[0].legend()
    fig.tight_layout()
    fig.savefig(test_dir / "amplitudes.png")
    plt.close(fig)

    _write_summary(test_dir, lines)
    return lines


def _write_summary(test_dir: Path, lines: list[str]) -> None:
    """Keep the settings part of info.md and replace the summary part."""
    p = Path(test_dir) / "info.md"
    head = p.read_text(encoding="utf-8").split("## Summary")[0].rstrip() + "\n" if p.exists() else ""
    body = "\n## Summary (automatic)\n" + "\n".join(f"- {l}" for l in lines) + "\n"
    p.write_text(head + body, encoding="utf-8")

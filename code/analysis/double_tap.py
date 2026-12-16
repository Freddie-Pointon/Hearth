"""analysis/double_tap.py - double-tap events (tap.py --double).

    save_event(path, dcap, event_id)   one event -> data/evt_####.npz
    load_event(path) -> dict
    make(test_dir) -> list of summary lines

Per event the Pico sends a full-speed snapshot around tap 1, one around tap 2 (if a second tap
started within the gap after the Pico re-armed) and a 1 ms envelope (max |x - baseline| per disc)
of the whole event. make() recomputes every event from the raw files and writes:
    events.csv              one row per event (gap, re-arm time, per-tap metrics)
    double_overview.png     typical event per block: envelope, threshold, re-arm level, both taps
    double_snapshots.png    typical event per block: the two full-speed snapshots
    info.md                 settings header (written by tap.py) + this summary
Discs not in the test's disc list (double.json, e.g. "AB") are left out of plots and "first".
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

import numpy as np

from . import common as cm

CH = cm.CHANNELS
EVENTS = "events.csv"
SETTINGS = "double.json"


# ---- files ------------------------------------------------------------------------------------
def save_event(path: Path, d, event_id: int) -> None:
    t1, t2 = d.tap1, d.tap2
    np.savez_compressed(
        path, adc1=t1.adc, trig1=t1.trigger_index, trig_ch1=t1.trigger_channel,
        adc2=(t2.adc if t2 is not None else np.zeros((3, 0), np.uint16)),
        trig2=(t2.trigger_index if t2 is not None else -1), trig_ch2=(t2.trigger_channel if t2 is not None else -1),
        env_counts=d.env_counts, env_t_ms=d.env_t_ms, gap_ms=d.gap_ms, rearm_ms=d.rearm_ms,
        env_hp_counts=(d.env_hp_counts if getattr(d, "env_hp_counts", None) is not None
                       else np.zeros((3, 0), np.uint16)),
        fs_per_channel=t1.fs_per_channel, skew_us=t1.skew_us, threshold_mv=t1.threshold_mv,
        fs_measured_agg=t1.fs_measured_agg, fifo_overflow=t1.fifo_overflow, ring_overrun=t1.ring_overrun,
        armed_baseline_counts=np.array(t1.armed_baseline_counts), timestamp=t1.timestamp,
        max_lag_ms=getattr(d, "max_lag_ms", float("nan")),
        event_id=event_id, settings=json.dumps(d.settings))


def load_event(path: Path) -> dict:
    with np.load(path, allow_pickle=False) as z:
        e = {k: z[k] for k in z.files}
    for k in ("gap_ms", "rearm_ms", "fs_per_channel", "skew_us", "threshold_mv", "fs_measured_agg"):
        e[k] = float(e[k])
    e["max_lag_ms"] = float(e["max_lag_ms"]) if "max_lag_ms" in e else float("nan")
    for k in ("trig1", "trig_ch1", "trig2", "trig_ch2", "event_id"):
        e[k] = int(e[k])
    e["timestamp"] = str(e["timestamp"])
    e["settings"] = json.loads(str(e["settings"]))
    hp = e.get("env_hp_counts")
    e["env_hp_counts"] = hp if hp is not None and hp.shape[1] > 0 else None    # None before cap-1.3
    e["fifo_overflow"] = bool(e["fifo_overflow"])
    e["ring_overrun"] = bool(e["ring_overrun"])
    return e


def tap_dict(e: dict, k: int) -> dict | None:
    """Snapshot k (1 or 2) in the same form as common.load_capture (for plot_burst/metrics)."""
    adc = e[f"adc{k}"]
    if adc.shape[1] == 0:
        return None
    return dict(adc=adc, fs_per_channel=e["fs_per_channel"], skew_us=e["skew_us"],
                trigger_index=e[f"trig{k}"], trigger_channel=e[f"trig_ch{k}"])


def read_settings(test_dir: Path) -> dict:
    p = Path(test_dir) / SETTINGS
    return cm.read_json(p) if p.exists() else {"discs": "ABC"}


# ---- metrics ---------------------------------------------------------------------------------
def event_metrics(e: dict, discs: str) -> dict:
    use = [CH.index(c) for c in discs]
    row = {"event_id": e["event_id"], "timestamp": e["timestamp"],
           "double": int(np.isfinite(e["gap_ms"])),
           "gap_ms": round(e["gap_ms"], 2) if np.isfinite(e["gap_ms"]) else "",
           "rearm_ms": round(e["rearm_ms"], 1) if np.isfinite(e["rearm_ms"]) else "",
           "max_lag_ms": round(e["max_lag_ms"], 1) if np.isfinite(e["max_lag_ms"]) else "",
           "fifo_overflow": int(e["fifo_overflow"]), "ring_overrun": int(e["ring_overrun"])}
    for k in (1, 2):
        cap = tap_dict(e, k)
        if cap is None:
            continue
        m = cm.capture_metrics(cap["adc"], cap["fs_per_channel"], cap["skew_us"], cap["trigger_index"],
                               discs=discs)
        on = np.array([cm.fnum(m[f"onset_us_{c}"]) for c in CH])
        sub = on[use]
        first = discs[int(np.nanargmin(sub))] if np.isfinite(sub).any() else ""
        row[f"t{k}_quality"] = m["quality"]
        row[f"t{k}_first"] = first
        for c in CH:
            row[f"t{k}_peak_mV_{c}"] = m[f"peak_mV_{c}"]
            row[f"t{k}_onset_us_{c}"] = m[f"onset_us_{c}"]
        for a, b in (("A", "B"), ("B", "C"), ("C", "A")):
            if a in discs and b in discs:
                row[f"t{k}_lag_{a}{b}_us"] = m[f"lag_{a}{b}_us"]
    return row


def event_columns(discs: str) -> list[str]:
    cols = ["event_id", "timestamp", "block", "tags", "double", "gap_ms", "rearm_ms"]
    for k in (1, 2):
        cols += [f"t{k}_quality", f"t{k}_first"]
        cols += [f"t{k}_lag_{a}{b}_us" for a, b in (("A", "B"), ("B", "C"), ("C", "A")) if a in discs and b in discs]
        cols += [f"t{k}_peak_mV_{c}" for c in discs] + [f"t{k}_onset_us_{c}" for c in discs]
    return cols + ["max_lag_ms", "fifo_overflow", "ring_overrun", "flag", "note"]


class EventLog:
    """events.csv, rewritten in full on every change (small file, always consistent)."""

    def __init__(self, path: Path, discs: str):
        self.path, self.cols, self.rows = Path(path), event_columns(discs), []

    def add(self, row: dict) -> None:
        self.rows.append({c: row.get(c, "") for c in self.cols})
        self.save()

    def save(self) -> None:
        with open(self.path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=self.cols)
            w.writeheader()
            w.writerows(self.rows)


def recompute(test_dir: Path, discs: str) -> list[dict]:
    """Recompute every event's metrics from the raw files, keeping block/tags/flag/note."""
    test_dir = Path(test_dir)
    old = {}
    p = test_dir / EVENTS
    if p.exists():
        old = {str(r["event_id"]): r for r in cm.read_manifest(p)}
    log = EventLog(p, discs)
    for f in sorted((test_dir / "data").glob("evt_*.npz")):
        e = load_event(f)
        row = event_metrics(e, discs)
        o = old.get(str(e["event_id"]), {})
        for k in ("block", "tags", "flag", "note"):
            row[k] = o.get(k, "")
        log.add(row)
    return log.rows


# ---- summary + figures ---------------------------------------------------------------------------
def _blocks(rows):
    out = {}
    for r in rows:
        out.setdefault((int(r.get("block") or 0), r.get("tags", "")), []).append(r)
    return [(t or f"block {b}", v) for (b, t), v in sorted(out.items())]


def _rng(v):
    v = np.array([x for x in v if np.isfinite(x)])
    if not v.size:
        return "-"
    return f"{np.median(v):.0f} ({v.min():.0f}-{v.max():.0f})" if v.size > 1 else f"{v[0]:.0f}"


def make(test_dir: Path) -> list[str]:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import plotstyle
    from . import standard_plots
    plotstyle.apply()

    test_dir = Path(test_dir)
    st = read_settings(test_dir)
    discs = st.get("discs", "ABC")
    rows = recompute(test_dir, discs)
    good = [r for r in rows if str(r.get("flag", "")).lower() != "bad"
            and not int(r.get("fifo_overflow") or 0) and not int(r.get("ring_overrun") or 0)]
    nd = sum(int(r["double"]) for r in good)
    gap = st.get("gap_ms", 250)
    mg = st.get("min_gap_ms", 0)
    trig = (f"fast-rise trigger {st.get('thr_mv', float('nan')):g} mV"
            if any((test_dir / "data").glob("evt_*.npz")) and
            load_event(sorted((test_dir / "data").glob("evt_*.npz"))[0])["env_hp_counts"] is not None
            else f"trigger {st.get('thr_mv', float('nan')):g} mV")
    lines = [f"{len(rows)} events, {nd} double taps detected (2nd tap {mg:g}-{gap:g} ms after tap 1, {trig})"
             + (f", {len(rows) - len(good)} excluded (flagged or capture error)" if len(good) < len(rows) else "")
             + f"  | discs used: {discs}"]
    lags = [cm.fnum(r.get("max_lag_ms")) for r in rows]
    if any(np.isfinite(lags)):
        lines.append(f"Pico processing lag (max per event) ms {_rng(lags)}  [overrun above 51 ms]")
    blocks = _blocks(good)
    for label, rs in blocks:
        d = [r for r in rs if int(r["double"])]
        line = (f"{label}: double {len(d)}/{len(rs)} | gap ms {_rng([cm.fnum(r['gap_ms']) for r in d])}"
                f" | ringing died after ms {_rng([cm.fnum(r['rearm_ms']) for r in rs])}")
        for k in (1, 2):
            rk = [r for r in rs if r.get(f"t{k}_first")]
            if rk:
                firsts = [r[f"t{k}_first"] for r in rk]
                line += f" | tap{k} first " + " ".join(f"{c}{firsts.count(c)}" for c in discs)
                if "A" in discs and "B" in discs:
                    line += f", lag A->B us {_rng([cm.fnum(r.get(f't{k}_lag_AB_us')) for r in rk])}"
        lines.append(line)
    if not blocks:
        standard_plots._write_summary(test_dir, lines)
        return lines

    thr = cm.fnum(st.get("thr_mv", np.nan))
    rearm_lvl = thr * st.get("rearm_pct", 50) / 100

    def typical(rs):
        d = [r for r in rs if int(r["double"])]
        pool = d or rs
        g = np.array([cm.fnum(r["gap_ms"]) for r in pool]) if d else np.arange(len(pool), dtype=float)
        return pool[int(np.argsort(g)[len(pool) // 2])]

    # overview: envelope of a typical event per block
    n = len(blocks)
    fig, axs = plt.subplots(n, 1, figsize=(11, 2.8 * n + 0.6), squeeze=False)
    for i, (label, rs) in enumerate(blocks):
        r = typical(rs)
        e = load_event(test_dir / "data" / f"evt_{int(r['event_id']):04d}.npz")
        ax = axs[i, 0]
        env = e["env_counts"].astype(float) * cm.MV_PER_COUNT
        hp = e["env_hp_counts"]
        if hp is not None:          # cap-1.3+: the trigger looks at fast rises; raw swing shown faintly
            hp = hp.astype(float) * cm.MV_PER_COUNT
            for c in discs:
                ax.step(e["env_t_ms"], env[CH.index(c)], where="post", lw=0.8, alpha=0.35,
                        color=plotstyle.CHANNEL_COLORS[c], label=f"disc {c} raw swing")
            for c in discs:
                ax.step(e["env_t_ms"], hp[CH.index(c)], where="post", lw=1.1,
                        color=plotstyle.CHANNEL_COLORS[c], label=f"disc {c} fast rise")
            ax.axhline(thr, color=plotstyle.PINK, ls="--", lw=0.8, label=f"trigger {thr:g} mV (fast rise)")
        else:
            for c in discs:
                ax.step(e["env_t_ms"], env[CH.index(c)], where="post", lw=1.0,
                        color=plotstyle.CHANNEL_COLORS[c], label=f"disc {c}")
            ax.axhline(thr, color=plotstyle.PINK, ls="--", lw=0.8, label=f"trigger {thr:g} mV")
            ax.axhline(rearm_lvl, color=plotstyle.SLATE, ls=":", lw=0.8, label=f"'ringing died' level {rearm_lvl:g} mV")
        ax.axvline(0, color=plotstyle.CHARCOAL, lw=0.8)
        ax.text(0, 1.0, " tap 1", transform=ax.get_xaxis_transform(), va="top", fontsize=8)
        if np.isfinite(e["rearm_ms"]):
            ax.axvspan(0, e["rearm_ms"], color=plotstyle.GREY, alpha=0.15, lw=0)
            ax.text(e["rearm_ms"], 0.88, f" ringing died {e['rearm_ms']:.0f} ms", transform=ax.get_xaxis_transform(),
                    va="top", fontsize=8, color=plotstyle.SLATE)
        if np.isfinite(e["gap_ms"]):
            ax.axvline(e["gap_ms"], color=plotstyle.CHARCOAL, lw=0.8)
            ax.text(e["gap_ms"], 1.0, f" tap 2 (+{e['gap_ms']:.0f} ms)", transform=ax.get_xaxis_transform(),
                    va="top", fontsize=8)
        ax.axvspan(gap, e["env_t_ms"][-1] + 1, color=plotstyle.LIGHT_PINK, alpha=0.12, lw=0)
        if mg > 0:
            ax.axvspan(0, mg, color=plotstyle.LIGHT_PINK, alpha=0.12, lw=0)
        ax.set(xlim=(e["env_t_ms"][0], e["env_t_ms"][-1] + 1), ylabel="max |swing| per ms (mV)",
               title=f"{label}  (typical event: evt_{int(r['event_id']):04d}"
                     + (")" if np.isfinite(e["gap_ms"]) else ", no tap 2)"))
        ax.grid(True)
        if i == 0:
            ax.legend(loc="upper right", fontsize=8, ncol=2)
    axs[-1, 0].set_xlabel(f"ms from tap 1   (pink: outside the {mg:g}-{gap:g} ms window for tap 2; "
                          f"grey: until the ringing died)")
    fig.tight_layout()
    fig.savefig(test_dir / "double_overview.png")
    plt.close(fig)

    # snapshots of the same typical events
    fig, axs = plt.subplots(n, 2, figsize=(11, 2.6 * n + 0.6), squeeze=False, sharey="row")
    for i, (label, rs) in enumerate(blocks):
        r = typical(rs)
        e = load_event(test_dir / "data" / f"evt_{int(r['event_id']):04d}.npz")
        for k in (1, 2):
            ax = axs[i, k - 1]
            cap = tap_dict(e, k)
            if cap is None:
                ax.text(0.5, 0.5, "no tap 2", ha="center", va="center", transform=ax.transAxes)
                ax.set_axis_off()
                continue
            keep = [CH.index(c) for c in discs]
            cap = dict(cap)
            cm.plot_burst(ax, cap, -6, 10, title=f"{label}: tap {k}", legend=(i == 0 and k == 1))
            for li, line in enumerate(ax.get_lines()[:3]):
                if li not in keep:
                    line.remove()
            if i == 0 and k == 1:
                ax.legend(loc="upper right")
    fig.tight_layout()
    fig.savefig(test_dir / "double_snapshots.png")
    plt.close(fig)

    standard_plots._write_summary(test_dir, lines)
    return lines

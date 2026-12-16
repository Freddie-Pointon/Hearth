"""analysis/phone_imu_sweep.py - T100: do phones on the table feel a pen double tap? (12 Dec 2026)

    py C:\\IoT\\code\\analysis\\phone_imu_sweep.py C:\\IoT\\research\\T100_phone_imu_sweep

Inputs (in the test folder): test.json (phone files, phone angles, true tap angles in sweep order),
data/taps.csv (puck_bridge: one row per double tap, t_rx = capture arrived on the laptop),
data/<phone>_imu.csv (server.py: raw Chrome devicemotion samples with laptop-clock times).

Method
  - Tap 1 time = capture arrival + a fixed lead, found from the phone responses themselves (the
    median time of the clearest accelerometer peaks); tap 2 time = tap 1 + the gap the puck measured.
  - Accelerometer response = |z - running median| (z = vertical for a phone lying flat); Chrome
    reports acceleration in 0.1 m/s^2 steps. Gyroscope response = |rotation rate| in deg/s.
  - Per tap and phone: largest response in a +-35 ms window (about 4 samples at 60 Hz) around each
    tap's predicted time. Noise reference: the same 70 ms window statistic over all quiet stretches
    (more than 1.3 s before / 0.2 s after any capture) while the phones lay on the table.
Outputs: results.json, response_vs_angle.png, timing_example.png.

Microphones (added after the run): each phone's own recording (data/<phone>_audio.wav, 16 kHz,
written by the server as frames arrive, lost frames filled with silence so the timeline is kept).
File time = audio_start time in the server log + sample index / 16 kHz. Per tap: high-pass 2 kHz,
|x|; the click pair = the position that maximises |x|(t) + |x|(t + puck gap) within +-150 ms of
the predicted tap 1; click level = peak in a 4 ms window (dBFS); onset = first sample above 25 %
of the tap-1 click peak in the 3 ms before it. Arrival difference between two phones = onset
difference. It contains a fixed offset (different audio start/latency of the two streams), so it
is compared with the air-path difference expected from the geometry (343 m/s) after removing the
median offset. Outputs: mic_clicks.csv, mic_arrival.png, results.json["mic"].
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

PINK, GREY, INK, MUTED = "#C6168D", "#A3A3A3", "#222222", "#777777"
HALF_WIN = 0.035          # s, half-width of the window at each predicted tap time
QUIET_K = 4               # samples in a quiet-window statistic (~70 ms at 60 Hz)


def load(test_dir: Path):
    t = json.loads((test_dir / "test.json").read_text(encoding="utf-8"))
    taps = pd.read_csv(test_dir / "data" / "taps.csv")
    taps["true"] = t["true_angles_in_order"][:len(taps)]
    phones = {}
    for name, p in t["phones"].items():
        d = pd.read_csv(test_dir / p["file"]).dropna(subset=["t_laptop_ms"]).copy()
        d["t"] = d.t_laptop_ms / 1000
        d["acc"] = (d.az - d.az.rolling(30, center=True, min_periods=5).median()).abs()
        d["gyro"] = np.sqrt(d.rot_alpha ** 2 + d.rot_beta ** 2 + d.rot_gamma ** 2)
        phones[name] = {"d": d, "angle": p["angle_deg"], "note": p.get("note", "")}
    return t, taps, phones


def peak(d, t0, col):
    w = d[(d.t >= t0 - HALF_WIN) & (d.t <= t0 + HALF_WIN)][col]
    return float(w.max()) if len(w) else float("nan")


def quiet_levels(d, taps):
    q = d[(d.t > taps.t_rx.min() - 3) & (d.t < taps.t_rx.max())]
    keep = np.ones(len(q), bool)
    for t_rx in taps.t_rx:
        keep &= ~((q.t > t_rx - 1.3) & (q.t < t_rx + 0.2)).values
    q = q[keep]
    acc = q.acc.rolling(QUIET_K).max().dropna()
    gyr = q.gyro.rolling(QUIET_K).max().dropna()
    return {"n_windows": int(len(acc)),
            "acc_p99": float(np.percentile(acc, 99)), "gyro_p99": float(np.percentile(gyr, 99)),
            "acc_ge_0.2_pct": float(100 * (acc >= 0.199).mean()),
            "gyro_ge_0.5_pct": float(100 * (gyr >= 0.5).mean())}


def analyse(test_dir: Path) -> dict:
    t, taps, phones = load(test_dir)
    # lead of tap 1 before the capture arrives: from the clearest accelerometer peaks of any phone
    leads = []
    for ph in phones.values():
        d = ph["d"]
        for t_rx in taps.t_rx:
            w = d[(d.t > t_rx - 0.8) & (d.t < t_rx - 0.4)]
            if len(w) and w.acc.max() >= 0.3:
                leads.append(float(w.t.values[np.argmax(w.acc.values)] - t_rx))
    lead = float(np.median(leads))

    rows = []
    for _, r in taps.iterrows():
        t1 = r.t_rx + lead
        t2 = t1 + r.gap_ms / 1000
        row = {"true_deg": int(r.true), "puck_deg": float(r.angle_deg), "gap_ms": float(r.gap_ms),
               "sharp_mV": float(r.sharp_mV)}
        for name, ph in phones.items():
            d = ph["d"]
            row[f"{name}_acc1"], row[f"{name}_acc2"] = peak(d, t1, "acc"), peak(d, t2, "acc")
            row[f"{name}_gyro1"], row[f"{name}_gyro2"] = peak(d, t1, "gyro"), peak(d, t2, "gyro")
        rows.append(row)
    res = pd.DataFrame(rows)
    quiet = {name: quiet_levels(ph["d"], taps) for name, ph in phones.items()}

    # "felt both taps": both windows above the phone's own 99th-percentile quiet level
    for name in phones:
        qa, qg = quiet[name]["acc_p99"], quiet[name]["gyro_p99"]
        res[f"{name}_acc_both"] = (res[f"{name}_acc1"] > qa) & (res[f"{name}_acc2"] > qa)
        res[f"{name}_gyro_both"] = (res[f"{name}_gyro1"] > qg) & (res[f"{name}_gyro2"] > qg)
    res.to_csv(test_dir / "phone_response.csv", index=False)

    out = {"lead_s": round(lead, 3), "lead_from_n": len(leads), "lead_spread_ms": round(1000 * np.ptp(leads), 1),
           "quiet": quiet, "taps": len(res),
           "felt_both_taps": {name: {"acc": [int(a) for a in res.true_deg[res[f"{name}_acc_both"]]],
                                     "gyro": [int(a) for a in res.true_deg[res[f"{name}_gyro_both"]]]}
                              for name in phones},
           "phones": {name: {"angle_deg": ph["angle"], "note": ph["note"]} for name, ph in phones.items()},
           "figures": [{"file": "response_vs_angle.png",
                        "caption": "Peak response of each phone at the two tap times, per tap spot"},
                       {"file": "timing_example.png",
                        "caption": "Raw phone signals around one double tap next to each phone"}]}
    plot(test_dir, res, phones, quiet, taps, lead)
    out["mic"] = mic_analysis(test_dir, t, taps, lead)
    out["nearest_phone"] = nearest_phone(test_dir, t, res, quiet)
    out["figures"].append({"file": "mic_arrival.png",
                           "caption": "Tap-click arrival difference between the two phones' microphones vs the air-path geometry"})
    (test_dir / "results.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    return out


SOUND = 343.0             # m/s


def nearest_phone(test_dir: Path, t: dict, res: pd.DataFrame, quiet: dict) -> dict:
    """Re-score for the selection question: which phone is CLOSEST to each tap (added after the run).
    Motion strength: per phone, best of (accelerometer, gyroscope) peak over the two tap windows,
    divided by that phone's own 99th-percentile quiet level; highest score wins.
    Mic timing: arrival difference minus an offset learned from the taps themselves (midpoint of
    the largest and smallest difference); positive = the first phone heard it first.
    Spots equally far from both phones are ties and are not scored."""
    names = list(t["phones"])
    ang = {n: t["phones"][n]["angle_deg"] for n in names}
    m = pd.read_csv(test_dir / "mic_clicks.csv")
    offset = float((m.diff_ms.max() + m.diff_ms.min()) / 2)
    dist = lambda a, b: abs((a - b + 180) % 360 - 180)
    rows = []
    for (_, x), (_, y) in zip(res.iterrows(), m.iterrows()):
        d = {n: dist(x.true_deg, ang[n]) for n in names}
        near = "tie" if d[names[0]] == d[names[1]] else min(d, key=d.get)
        sc = {n: max(max(x[f"{n}_acc1"], x[f"{n}_acc2"]) / quiet[n]["acc_p99"],
                     max(x[f"{n}_gyro1"], x[f"{n}_gyro2"]) / quiet[n]["gyro_p99"]) for n in names}
        rows.append({"true_deg": int(x.true_deg), "nearest": near,
                     **{f"{n}_score": round(sc[n], 2) for n in names},
                     "motion_pick": max(sc, key=sc.get),
                     "mic_minus_offset_ms": round(float(y.diff_ms - offset), 2),
                     "mic_pick": names[0] if y.diff_ms - offset > 0 else names[1]})
    n = pd.DataFrame(rows)
    n.to_csv(test_dir / "nearest_phone.csv", index=False)
    s = n[n.nearest != "tie"]
    return {"scored_spots": int(len(s)), "ties": int((n.nearest == "tie").sum()),
            "motion_correct": int((s.motion_pick == s.nearest).sum()),
            "mic_correct": int((s.mic_pick == s.nearest).sum()),
            "motion_wrong_at": [int(a) for a in s.true_deg[s.motion_pick != s.nearest]],
            "mic_wrong_at": [int(a) for a in s.true_deg[s.mic_pick != s.nearest]],
            "mic_offset_learned_ms": round(offset, 2)}


def mic_analysis(test_dir: Path, t: dict, taps: pd.DataFrame, lead: float) -> dict:
    import wave
    from scipy.signal import butter, sosfiltfilt
    fs = 16000
    sos = butter(4, 2000, "hp", fs=fs, output="sos")
    starts = {}
    for line in (test_dir / "data" / "server_events.jsonl").read_text(encoding="utf-8").splitlines():
        e = json.loads(line)
        if e.get("event") == "audio_start":
            starts[e["name"]] = e["t"]
    names = [n for n, p in t["phones"].items() if p.get("audio")]
    env = {}
    for n in names:
        w = wave.open(str(test_dir / t["phones"][n]["audio"]))
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768
        w.close()
        env[n] = np.abs(sosfiltfilt(sos, x))
    db = lambda v: float(20 * np.log10(max(v, 1e-6)))
    rows = []
    for _, r in taps.iterrows():
        t1 = r.t_rx + lead
        g = int(round(r.gap_ms / 1000 * fs))
        row = {"true_deg": int(r.true), "puck_deg": float(r.angle_deg)}
        for n in names:
            e = env[n]
            c = int((t1 - starts[n]) * fs)
            a, b = c - int(0.15 * fs), c + int(0.15 * fs)
            score = np.convolve(e[a:b] + e[a + g:b + g], np.ones(8) / 8, "same")
            i1 = a + int(np.argmax(score))
            p1, p2 = e[i1 - 16:i1 + 48].max(), e[i1 + g - 16:i1 + g + 48].max()
            seg = e[i1 - 48:i1 + 48]
            onset = i1 - 48 + int(np.argmax(seg > 0.25 * p1))
            row[f"{n}_onset_s"] = onset / fs + starts[n] - t1
            row[f"{n}_click1_dBFS"], row[f"{n}_click2_dBFS"] = db(p1), db(p2)
            row[f"{n}_background_dBFS"] = db(float(np.median(e[a - int(0.5 * fs):a])))
        rows.append(row)
    m = pd.DataFrame(rows)
    a_name, b_name = names[0], names[1]
    geo = t["geometry_assumed"]
    pos = lambda ang, rad: np.array([rad * np.cos(np.radians(ang)), rad * np.sin(np.radians(ang))])
    pa, pb = (pos(t["phones"][n]["angle_deg"], geo["phone_radius_m"]) for n in (a_name, b_name))
    m["diff_ms"] = (m[f"{b_name}_onset_s"] - m[f"{a_name}_onset_s"]) * 1000
    m["expected_ms"] = [(np.linalg.norm(pos(x, geo["tap_radius_m"]) - pb) -
                         np.linalg.norm(pos(x, geo["tap_radius_m"]) - pa)) / SOUND * 1000 for x in m.true_deg]
    offset = float(np.median(m.diff_ms - m.expected_ms))
    m["residual_ms"] = m.diff_ms - m.expected_ms - offset
    m["level_diff_dB"] = ((m[f"{a_name}_click1_dBFS"] + m[f"{a_name}_click2_dBFS"]) -
                          (m[f"{b_name}_click1_dBFS"] + m[f"{b_name}_click2_dBFS"])) / 2
    m.to_csv(test_dir / "mic_clicks.csv", index=False)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(8, 3.6))
    style(ax)
    xs = np.arange(0, 360, 5)
    curve = [(np.linalg.norm(pos(x, geo["tap_radius_m"]) - pb) - np.linalg.norm(pos(x, geo["tap_radius_m"]) - pa))
             / SOUND * 1000 for x in xs]
    ax.plot(xs, curve, color=GREY, ls="--", lw=2, label="expected from geometry (air, 343 m/s)")
    ax.plot(m.true_deg, m.diff_ms - offset, color=PINK, lw=0, marker="o", ms=8, mec="white", mew=2,
            label=f"measured, minus a fixed {offset:.1f} ms offset")
    for n, lk in ((a_name, PINK), (b_name, GREY)):
        ax.axvline(t["phones"][n]["angle_deg"], color=lk, lw=1, ls=":")
        ax.text(t["phones"][n]["angle_deg"], ax.get_ylim()[1], f" {n}'s phone", fontsize=8, color=INK, va="top")
    ax.set_xticks(range(0, 360, 30))
    ax.set_xlabel("tap spot (deg)", color=MUTED, fontsize=9)
    ax.set_ylabel(f"{b_name} - {a_name} arrival (ms)", color=MUTED, fontsize=9)
    ax.legend(frameon=False, fontsize=8.5, loc="lower right")
    fig.tight_layout()
    fig.savefig(test_dir / "mic_arrival.png", dpi=150)
    plt.close(fig)
    return {"pair": f"{b_name} - {a_name}", "offset_ms": round(offset, 2),
            "diff_range_ms": [round(float(m.diff_ms.min()), 1), round(float(m.diff_ms.max()), 1)],
            "corr_with_geometry": round(float(np.corrcoef(m.diff_ms, m.expected_ms)[0, 1]), 3),
            "max_abs_residual_ms": round(float(m.residual_ms.abs().max()), 2),
            "rms_residual_ms": round(float(np.sqrt((m.residual_ms ** 2).mean())), 2),
            "level_diff_dB_range": [round(float(m.level_diff_dB.min()), 1), round(float(m.level_diff_dB.max()), 1)],
            "click_peak_dBFS_range": [round(float(m.filter(like="click").min().min()), 1),
                                      round(float(m.filter(like="click").max().max()), 1)]}


def style(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color("#BBBBBB")
    ax.tick_params(colors=MUTED, labelsize=9)
    ax.grid(axis="y", color="#EEEEEE", linewidth=0.8)
    ax.set_axisbelow(True)


def plot(test_dir, res, phones, quiet, taps, lead):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    names = list(phones)
    look = {names[0]: dict(color=PINK, marker="o", ls="-"), names[1]: dict(color=GREY, marker="s", ls="--")}
    fig, axes = plt.subplots(2, 1, figsize=(8, 6.2), sharex=True)
    for ax, kind, unit, title in ((axes[0], "acc", "m/s\u00b2", "Accelerometer (vertical)"),
                                  (axes[1], "gyro", "\u00b0/s", "Gyroscope")):
        style(ax)
        for name in names:
            y = np.maximum(res[f"{name}_{kind}1"], res[f"{name}_{kind}2"])
            lk = look[name]
            ax.plot(res.true_deg, y, color=lk["color"], ls=lk["ls"], lw=2, marker=lk["marker"], ms=8,
                    mec="white", mew=2, label=f"{name}'s phone (at {phones[name]['angle']}\u00b0)")
            ax.axvline(phones[name]["angle"], color=lk["color"], lw=1, ls=":", alpha=0.8)
            q = quiet[name][f"{kind}_p99"]
            ax.axhline(q, color=lk["color"], lw=1, alpha=0.35)
        ax.set_ylabel(f"peak ({unit})", color=MUTED, fontsize=9)
        ax.set_title(title, loc="left", fontsize=10, color=INK)
    axes[1].set_xticks(range(0, 360, 30))
    axes[1].set_xlabel("tap spot (deg, 0 = towards disc A)", color=MUTED, fontsize=9)
    axes[0].legend(frameon=False, fontsize=9, loc="upper center", ncol=2)
    fig.text(0.01, 0.005, "Dotted lines: phone positions. Faint horizontal lines: each phone's 99th-percentile "
             "level in quiet 70 ms windows. Chrome reports acceleration in 0.1 m/s\u00b2 steps.",
             fontsize=7.5, color=MUTED)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(test_dir / "response_vs_angle.png", dpi=150)
    plt.close(fig)

    # timing example: tap next to each phone
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.2), sharey=False)
    for ax, name in zip(axes, names):
        style(ax)
        ang = phones[name]["angle"]
        r = taps[taps.true == ang].iloc[0]
        t1 = r.t_rx + lead
        t2 = t1 + r.gap_ms / 1000
        kind = "acc" if name == names[0] else "gyro"
        unit = "m/s\u00b2" if kind == "acc" else "\u00b0/s"
        for n2 in names:
            d = phones[n2]["d"]
            w = d[(d.t > t1 - 0.4) & (d.t < t2 + 0.4)]
            lk = look[n2]
            ax.plot((w.t - t1) * 1000, w[kind], color=lk["color"], ls=lk["ls"], lw=1.6,
                    drawstyle="steps-mid", label=f"{n2}'s phone")
        for tt, lab in ((0, "tap 1"), ((t2 - t1) * 1000, "tap 2")):
            ax.axvline(tt, color=INK, lw=0.8, ls=":")
            ax.text(tt, ax.get_ylim()[1] * 0.95, " " + lab, fontsize=8, color=INK, va="top")
        ax.set_title(f"Tap next to {name}'s phone ({ang}\u00b0): {'accelerometer' if kind == 'acc' else 'gyroscope'}",
                     loc="left", fontsize=9.5, color=INK)
        ax.set_xlabel("ms from tap 1 (puck time)", color=MUTED, fontsize=9)
        ax.set_ylabel(unit, color=MUTED, fontsize=9)
    axes[0].legend(frameon=False, fontsize=8, loc="center right")
    fig.tight_layout()
    fig.savefig(test_dir / "timing_example.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    print(json.dumps(analyse(Path(sys.argv[1])), indent=1))

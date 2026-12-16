"""led_noise.py - does the LED ring add noise to discs A, B, C?  (hands off, no taps)

    py C:\\IoT\\code\\led_noise.py [--secs 10] [--snaps 5] [--bright 60] [--config C12]
    py C:\\IoT\\code\\led_noise.py --replot T066

Steps, in this order (repeats catch drift): off -> arc -> full -> glide -> arc -> off
    off    ring powered, all LEDs dark
    arc    5-LED warm arc at 0 deg (the product's resting state, held while armed)
    full   all 24 LEDs warm at the same brightness (worst case the product would show)
    glide  arc gliding 0 -> 180 -> 0 deg continuously, 400 ms per leg, 50 frames/s
           (worst case: in the product a glide only happens between events)
Each step: LED command, 1 s settle, DIAG for --secs (max |deviation| per 250 ms window),
then --snaps raw 60 ms snapshots (noise rms, the trigger's fast-rise signal, spectrum).

Pass (agreed 6 Dec 2026), for the arc on every disc:
    median 250 ms max deviation rises < 2 mV over off, and nothing reaches 20 mV
    (half the 40 mV double-tap trigger) - DIAG windows and the fast-rise peak.

Saved in C:\\IoT\\research\\T###_led_noise\\ : data\\ (diag_*.txt, snap_*.npz), info.md,
led_noise_windows.png, led_noise_spectrum.png. Summary printed and copied to the clipboard.
"""
from __future__ import annotations

import argparse
import re
import sys
import time
from datetime import datetime
from pathlib import Path

import numpy as np

CODE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(CODE_DIR))

from analysis import common as cm                         # noqa: E402
from picolink import CHANNELS, MV_PER_COUNT, PicoError, PicoLink   # noqa: E402
import plotstyle as ps                                    # noqa: E402

LINE = "-" * 72
SETTLE_S = 1.0
HP_W = 333                 # firmware fast rise: sample minus mean of the previous 2 ms (333 samples/disc)
HP_RUN = 3                 # ... above threshold for 3 samples in a row
TRIGGER_MV = 40.0          # double-tap trigger used in T058-T065
LIMIT_MV = 20.0            # half the trigger
RISE_MV = 2.0              # allowed rise of the median window max-deviation over off
STATE_COLOURS = {"off": ps.GREY, "arc": ps.PINK, "full": ps.CHARCOAL, "glide": ps.LIGHT_PINK}


def to_clipboard(text: str) -> bool:
    import subprocess
    try:
        subprocess.run(["clip"], input=("\ufeff" + text).encode("utf-16-le"), check=True)
        return True
    except Exception:
        return False


def steps(bright: float):
    arc = ("ARC", 0, bright)
    return [("off", ("OFF",)), ("arc", arc), ("full", ("FULL", bright)),
            ("glide", ("SWEEP", 0, 180, 400, bright)), ("arc", arc), ("off", ("OFF",))]


# ---- run --------------------------------------------------------------------------------
def run(args) -> None:
    test_id = cm.next_test_id()
    test_dir = cm.RESEARCH / f"{test_id}_{args.name}"
    data = test_dir / "data"
    data.mkdir(parents=True)
    plan = steps(args.bright)
    try:
        pico = PicoLink(upload=not args.no_upload)
    except PicoError as e:
        data.rmdir()
        test_dir.rmdir()
        sys.exit(f"ERROR: {e}")

    info = [f"# {test_id} {args.name}", "",
            f"- date: {datetime.now():%Y-%m-%d %H:%M}",
            f"- setup: {args.config}",
            f"- command: `py led_noise.py {' '.join(sys.argv[1:])}`",
            "- mode: hands off, no taps; LED ring states " + " -> ".join(s for s, _ in plan),
            f"- per step: LED command, {SETTLE_S:g} s settle, DIAG {args.secs:g} s (max |deviation| per 250 ms "
            f"window), {args.snaps} raw 60 ms snapshots (166.7 kS/s per disc)",
            f"- LED: warm (255,100,0) x {min(args.bright, 80):g}/255; arc = 5 LEDs at 0 deg; full = all 24; "
            "glide = arc 0 -> 180 -> 0 deg, 400 ms per leg, 50 frames/s; off = ring powered, dark",
            f"- code: {cm.code_version()} | {pico.banner.replace('READY ', '')}", ""]
    (test_dir / "info.md").write_text("\n".join(info), encoding="utf-8")
    total_s = len(plan) * (SETTLE_S + args.secs + 0.4 * args.snaps)
    print(f"\n{LINE}\n{test_id} {args.name}  (setup {args.config})  LED noise, hands off\n{LINE}")
    print(f"Ring where it sits in the puck, wires routed as they will be.\n"
          f"Hands off the table, discs and cables for about {total_s:.0f} s.")
    input("Press Enter to start ... ")

    try:
        for k, (state, cmd) in enumerate(plan, 1):
            reply = pico.led(*cmd)
            print(f"\n[{k}/{len(plan)}] {state:5s}  ({reply})  settling ...")
            time.sleep(SETTLE_S)
            lines = pico.diag(int(args.secs * 1000), on_line=lambda _l: None)
            (data / f"diag_{k}_{state}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
            d = parse_diag(lines)
            print("   DIAG max dev per 250 ms (median / max) mV:  "
                  + "  ".join(f"{c} {np.median(d['win'][:, j]):4.1f}/{d['win'][:, j].max():4.1f}"
                              for j, c in enumerate(CHANNELS))
                  + ("" if d["led_frames"] is None else f"   frames {d['led_frames']}"))
            for i in range(1, args.snaps + 1):
                adc, meta = pico.snap()
                np.savez_compressed(data / f"snap_{k}_{state}_{i}.npz", adc=adc, state=state, step=k,
                                    fs_per_channel=meta["fs_per_channel"], fifo_overflow=meta["fifo_overflow"],
                                    elapsed_us=meta["elapsed_us"], timestamp=meta["timestamp"])
            print(f"   {args.snaps} snapshots saved")
    except KeyboardInterrupt:
        print("\nStopped early - analysing what was recorded.")
    finally:
        try:
            pico.led("OFF")
        except Exception:
            pass
        pico.close()
    finish(test_dir, test_id)


# ---- analysis -----------------------------------------------------------------------------
def parse_diag(lines) -> dict:
    win, base, rate, over, frames = [], None, float("nan"), None, None
    for ln in lines:
        if ln.startswith("DIAG live") and "|" in ln:
            left, right = ln.split("|")
            tok = left.split()
            if len(tok) < 3 or not tok[2].isdigit():  # column-header line
                continue
            if int(tok[2]) >= 100:                # first row is printed before the baseline exists
                win.append([float(x) for x in right.split()])
        elif ln.startswith("DIAG base_counts"):
            base = [int(x) for x in ln.split()[2:5]]
        elif ln.startswith("DIAG total="):
            m = re.search(r"rate=(\d+)\s+fifo_over=(\d)", ln)
            if m:
                rate, over = float(m.group(1)), int(m.group(2))
        elif ln.startswith("DIAG led_frames"):
            frames = int(ln.split()[2])
    return {"win": np.array(win).reshape(-1, 3), "base": base, "rate": rate, "fifo_over": over,
            "led_frames": frames}


def fast_rise(x_mv: np.ndarray) -> np.ndarray:
    """Firmware's trigger signal: each sample minus the mean of the previous HP_W samples."""
    c = np.concatenate([[0.0], np.cumsum(x_mv)])
    n = np.arange(HP_W, len(x_mv))
    return x_mv[n] - (c[n] - c[n - HP_W]) / HP_W


def sustained_peak(h: np.ndarray) -> float:
    """Largest |h| held for HP_RUN samples in a row (what the trigger compares with its threshold)."""
    a = np.abs(h)
    return float(np.max(np.minimum.reduce([a[i:len(a) - HP_RUN + 1 + i] for i in range(HP_RUN)])))


def analyse(test_dir: Path) -> dict:
    data = test_dir / "data"
    steps_found = []
    for p in sorted(data.glob("diag_*.txt"), key=lambda p: int(p.stem.split("_")[1])):
        k, state = int(p.stem.split("_")[1]), p.stem.split("_")[2]
        d = parse_diag(p.read_text(encoding="utf-8").splitlines())
        snaps = []
        for q in sorted(data.glob(f"snap_{k}_{state}_*.npz")):
            z = np.load(q)
            x = z["adc"].astype(np.float64)[:, :9999] * MV_PER_COUNT   # snapshots are 9999 or 10000 long
            fs = float(z["fs_per_channel"])
            row = {"fifo_over": bool(z["fifo_overflow"])}
            row["rms"] = [float(np.std(x[j])) for j in range(3)]
            hs = [fast_rise(x[j]) for j in range(3)]
            row["hp_rms"] = [float(np.std(h)) for h in hs]
            row["hp_peak"] = [sustained_peak(h) for h in hs]
            xx = x - x.mean(axis=1, keepdims=True)
            win = np.hanning(xx.shape[1])
            X = np.fft.rfft(xx * win, axis=1)
            row["psd"] = (np.abs(X) ** 2) / (fs * np.sum(win ** 2))      # mV^2/Hz (one-sided x0.5)
            row["f"] = np.fft.rfftfreq(xx.shape[1], 1.0 / fs)
            snaps.append(row)
        steps_found.append({"k": k, "state": state, "diag": d, "snaps": snaps})
    return {"steps": steps_found}


def summarise(res: dict) -> tuple[list[str], dict]:
    by_state: dict = {}
    for st in res["steps"]:
        s = by_state.setdefault(st["state"], {"win": [], "hp_rms": [], "hp_peak": [], "rms": [], "fifo": 0,
                                              "steps": []})
        s["steps"].append(st["k"])
        if len(st["diag"]["win"]):
            s["win"].append(st["diag"]["win"])
        s["fifo"] += int(st["diag"]["fifo_over"] or 0) + sum(r["fifo_over"] for r in st["snaps"])
        for r in st["snaps"]:
            s["hp_rms"].append(r["hp_rms"])
            s["hp_peak"].append(r["hp_peak"])
            s["rms"].append(r["rms"])
    stats = {}
    for name, s in by_state.items():
        w = np.vstack(s["win"]) if s["win"] else np.full((1, 3), np.nan)
        stats[name] = {
            "win_med": np.median(w, axis=0), "win_max": np.max(w, axis=0),
            "rms": np.median(np.array(s["rms"]), axis=0) if s["rms"] else np.full(3, np.nan),
            "hp_rms": np.median(np.array(s["hp_rms"]), axis=0) if s["hp_rms"] else np.full(3, np.nan),
            "hp_peak": np.max(np.array(s["hp_peak"]), axis=0) if s["hp_peak"] else np.full(3, np.nan),
            "fifo": s["fifo"], "steps": s["steps"], "n_win": len(w),
        }

    def fmt(v, p=1):
        return " / ".join(f"{x:.{p}f}" for x in v)

    lines = ["discs A / B / C, mV.  win = max |deviation| per 250 ms DIAG window; "
             "rise = fast-rise signal the trigger sees (sample minus mean of previous 2 ms)"]
    for name in ("off", "arc", "full", "glide"):
        if name not in stats:
            continue
        t = stats[name]
        lines.append(f"{name:5s} (steps {','.join(map(str, t['steps']))}): win median {fmt(t['win_med'])} "
                     f"| win max {fmt(t['win_max'], 0)} | raw rms {fmt(t['rms'])} | rise rms {fmt(t['hp_rms'])} "
                     f"| rise peak (3 in a row) {fmt(t['hp_peak'])}"
                     + (f" | FIFO overflow x{t['fifo']}" if t["fifo"] else ""))
    verdict = {}
    if "off" in stats:
        off = stats["off"]
        for name in ("arc", "full", "glide"):
            if name not in stats:
                continue
            t = stats[name]
            rise = t["win_med"] - off["win_med"]
            worst = np.maximum(t["win_max"], t["hp_peak"])
            ok = bool(np.all(rise < RISE_MV) and np.all(worst < LIMIT_MV))
            verdict[name] = ok
            lines.append(f"{name} vs off: median rise {fmt(rise)}  (limit < {RISE_MV:g}); worst window/rise peak "
                         f"{fmt(worst, 0)}  (limit < {LIMIT_MV:g}) -> {'PASS' if ok else 'FAIL'}"
                         + ("" if name == "arc" else "  [info]"))
    return lines, {"stats": stats, "verdict": verdict}


def plots(res: dict, test_dir: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ps.apply()
    steps_ = res["steps"]

    # 1. DIAG windows per step
    fig, axs = plt.subplots(1, 3, figsize=(13, 4), sharey=True)
    rng = np.random.default_rng(0)
    for j, (ax, c) in enumerate(zip(axs, CHANNELS)):
        for i, st in enumerate(steps_):
            w = st["diag"]["win"][:, j] if len(st["diag"]["win"]) else np.array([])
            col = STATE_COLOURS.get(st["state"], ps.SLATE)
            ax.scatter(i + rng.uniform(-0.18, 0.18, len(w)), w, s=10, color=col, alpha=0.7, lw=0)
            if len(w):
                ax.plot([i - 0.3, i + 0.3], [np.median(w)] * 2, color=col, lw=2.5)
        ax.axhline(LIMIT_MV, color=ps.SLATE, ls="--", lw=1)
        ax.text(len(steps_) - 0.5, LIMIT_MV, f"{LIMIT_MV:g} mV limit", ha="right", va="bottom", fontsize=8,
                color=ps.SLATE)
        ax.set_xticks(range(len(steps_)), [f"{st['k']}\n{st['state']}" for st in steps_])
        ax.set_title(f"Disc {c}")
        ax.grid(axis="y")
    axs[0].set_ylabel("max |deviation| per 250 ms window (mV)")
    fig.suptitle("LED ring on/off: DIAG noise windows (bar = median)")
    fig.savefig(test_dir / "led_noise_windows.png")
    plt.close(fig)

    # 2. spectrum per state (mean PSD over all snapshots of that state)
    fig, axs = plt.subplots(1, 3, figsize=(13, 4), sharey=True)
    for j, (ax, c) in enumerate(zip(axs, CHANNELS)):
        for name in ("off", "full", "glide", "arc"):           # arc drawn last, on top
            rows = [r for st in steps_ if st["state"] == name for r in st["snaps"]]
            if not rows:
                continue
            f = rows[0]["f"]
            p = np.mean([r["psd"][j] for r in rows], axis=0)
            ax.semilogx(f[1:], 10 * np.log10(p[1:] + 1e-12), color=STATE_COLOURS[name],
                        lw=1.6 if name == "arc" else 1.0, label=name)
        ax.set_xlim(20, f[-1])
        ax.set_title(f"Disc {c}")
        ax.set_xlabel("frequency (Hz)")
        ax.grid(True, which="both")
    axs[0].set_ylabel("noise PSD (dB re 1 mV²/Hz)")
    axs[-1].legend()
    fig.suptitle("LED ring states: noise spectrum (mean of 60 ms snapshots)")
    fig.savefig(test_dir / "led_noise_spectrum.png")
    plt.close(fig)


def finish(test_dir: Path, test_id: str) -> None:
    print(f"\n{LINE}\nAnalysing {test_dir.name} ...")
    res = analyse(test_dir)
    lines, out = summarise(res)
    try:
        plots(res, test_dir)
        lines.append("figures: led_noise_windows.png, led_noise_spectrum.png")
    except Exception as e:
        lines.append(f"plots failed: {e!r}")
    info = test_dir / "info.md"
    text = info.read_text(encoding="utf-8") if info.exists() else f"# {test_dir.name}\n"
    text = text.split("\n## Summary (automatic)")[0].rstrip() + "\n\n## Summary (automatic)\n" \
        + "\n".join(f"- {l}" for l in lines) + "\n"
    info.write_text(text, encoding="utf-8")
    cm.write_json(test_dir / "results.json", {
        "verdict": out["verdict"],
        "stats": {k: {kk: (vv.tolist() if hasattr(vv, "tolist") else vv) for kk, vv in v.items()}
                  for k, v in out["stats"].items()}})
    try:
        import build_workbook
        build_workbook.build()
        wb = "workbook refreshed"
    except Exception as e:
        wb = f"workbook NOT refreshed ({e!r})"
    msg = "\n".join([f"{test_id} {test_dir.name[5:]} - summary"] + [f"  {l}" for l in lines])
    print(f"{LINE}\n{msg}\n{LINE}")
    print(f"Saved in {test_dir}  |  {wb}" + ("  |  summary copied to clipboard" if to_clipboard(msg) else ""))


def main():
    ap = argparse.ArgumentParser(description="LED ring noise test (hands off).", usage=__doc__)
    ap.add_argument("--name", default="led_noise")
    ap.add_argument("--secs", type=float, default=10.0, help="DIAG length per step, s (default 10)")
    ap.add_argument("--snaps", type=int, default=5, help="raw 60 ms snapshots per step (default 5)")
    ap.add_argument("--bright", type=float, default=60.0, help="LED brightness 0-255, firmware cap 80 (default 60)")
    ap.add_argument("--config", default="C12", help="setup ID (default C12 = C11 + LED ring)")
    ap.add_argument("--no-upload", action="store_true", help="skip the firmware upload")
    ap.add_argument("--replot", metavar="T###", help="re-analyse an existing test")
    args = ap.parse_args()
    if args.replot:
        d = cm.find_test_dir(args.replot)
        finish(d, args.replot)
    else:
        run(args)


if __name__ == "__main__":
    main()

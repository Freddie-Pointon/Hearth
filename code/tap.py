"""tap.py - run a test: capture taps, save everything, make the standard plots, refresh the workbook.

    py C:\\IoT\\code\\tap.py <name> "<tags>:<taps>" "<tags>:<taps>" ...  [--thr 30] [--pre 20] [--post 30]

    e.g.  py C:\\IoT\\code\\tap.py balance "near=A:5" "near=B:5" "near=C:5" "dist=15 strength=light:10"

Each quoted block = tags (free text, key=value) + number of taps. With no blocks given it asks
for tags block by block (Enter on an empty line = finish).
During a block it arms automatically: tap once per ARMED. Any key pauses
(then: Enter = carry on, s = skip the rest of this block, q = stop the test).
Taps where the desk wasn't quiet at the start are kept but don't count towards the block.
--discs lists the discs that are plugged in (default ABC); the others are ignored when scoring.
--replot T### --discs AB re-scores an existing test and records which discs were plugged in.

Saved in C:\\IoT\\research\\T###_<name>\\ : data\\ (raw), taps.csv, info.md (settings + summary),
waveforms.png, arrival.png, amplitudes.png. The summary is printed and copied to the clipboard.

    py C:\\IoT\\code\\tap.py --replot T002     re-make the plots/summary of an existing test

Angle (3 Dec 2026): with all three discs in use every tap prints its estimated direction
(analysis/angle.py: 0 = towards A, anticlockwise, B 120, C 240) and the summary adds an angle
section + angles.png. A block tagged angle=40 also prints the error against that spot.
    py C:\\IoT\\code\\tap.py sweep40 --sweep 40 [--taps 5] [--dist 15 30] [--tool pen] [--tags "k=v"] --thr 40
    = blocks "angle=0 dist=15 tool=pen:5", "angle=40 ...", ... "angle=320 ..." (0 = towards A),
      one full circle per distance.

Double-tap mode (one ARMED = one double tap):
    py C:\\IoT\\code\\tap.py <name> --double "<tags>:<events>" ... [--gap 400] [--min-gap 100] [--env 450]
                                         [--rearm 50] [--quiet 5] [--discs AB]
    Both taps are detected on fast rises (sample minus the mean of the previous 2 ms, 3 samples
    in a row above --thr, default 15 mV), which ignores the desk's slow wobble (cap-1.3).
    Tap 2 = first trigger crossing between min-gap and gap ms after tap 1. --rearm/--quiet only
    set when the ringing counts as "died" (reported, not used for detection since cap-1.2).
    Full-speed snapshots around both taps + a 1 ms envelope of the whole event (pre 10 / post 15 ms
    by default). Saved as data\\evt_####.npz + events.csv; plots double_overview.png and
    double_snapshots.png. --discs lists the discs that are plugged in (others are ignored).
    --sharp-gate MV (12 Dec 2026, pen taps): after each event, high-pass tap 1 at 2 kHz; if no disc
    goes above MV in the 5 ms after the trigger it is a footstep / knock, not a pen tap: the event is
    saved but flagged bad (note says why) and not counted, and the Pico re-arms. Off by default (0)
    because knuckle and finger taps are much less sharp. T095: footsteps 10-12 mV, pen taps >= 181 mV.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

import numpy as np

CODE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(CODE_DIR))

from analysis import angle as ang                         # noqa: E402
from analysis import common as cm                         # noqa: E402
from analysis import standard_plots                       # noqa: E402
from picolink import CHANNELS, PicoError, PicoLink        # noqa: E402

LINE = "-" * 72
DEFAULTS = {"thr": 30.0, "pre": 20.0, "post": 30.0}
DOUBLE_DEFAULTS = {"pre": 10.0, "post": 15.0, "thr": 15.0}
REARM_S = 1.0
SHARP_HP_HZ = 2000.0       # --sharp-gate: high-pass corner
SHARP_WIN_MS = 5.0         # --sharp-gate: window after the tap-1 trigger


def _hp_biquad(f0: float, fs: float, q: float):
    w = 2 * np.pi * f0 / fs
    al, c = np.sin(w) / (2 * q), np.cos(w)
    b = np.array([(1 + c) / 2, -(1 + c), (1 + c) / 2])
    a = np.array([1 + al, -2 * c, 1 - al])
    return b / a[0], a / a[0]


def sharp_peak_mv(e: dict) -> float:
    """Largest |x| over the discs after a causal 4th-order Butterworth high-pass at SHARP_HP_HZ,
    in the SHARP_WIN_MS after tap 1's trigger (mV). Footsteps ~10-12 mV (noise), pen taps >= 181 mV
    (T095). No scipy needed; same result as scipy butter(4, 2000, 'hp') + sosfilt."""
    adc = e["adc1"]
    if adc.shape[1] == 0:
        return float("nan")
    fs, ti = float(e["fs_per_channel"]), int(e["trig1"])
    x = adc.astype(float) * cm.MV_PER_COUNT
    x -= x[:, :int(3e-3 * fs)].mean(axis=1)[:, None]
    end = min(x.shape[1], ti + int(SHARP_WIN_MS * 1e-3 * fs))
    x = x[:, :end]
    for q in (0.5411961, 1.3065630):              # 4th-order Butterworth = two biquads
        b, a = _hp_biquad(SHARP_HP_HZ, fs, q)
        y = np.zeros_like(x)
        for ch in range(x.shape[0]):
            x1 = x2 = y1 = y2 = 0.0
            xc, yc = x[ch], y[ch]
            for n in range(xc.size):
                xn = xc[n]
                yn = b[0] * xn + b[1] * x1 + b[2] * x2 - a[1] * y1 - a[2] * y2
                yc[n] = yn
                x2, x1, y2, y1 = x1, xn, y1, yn
        x = y
    return float(np.abs(x[:, ti:end]).max())


def key_pressed() -> bool:
    try:
        import msvcrt
    except ImportError:
        return False
    if msvcrt.kbhit():
        msvcrt.getwch()
        return True
    return False


def to_clipboard(text: str) -> bool:
    try:
        subprocess.run(["clip"], input=("\ufeff" + text).encode("utf-16-le"), check=True)
        return True
    except Exception:
        return False


def parse_block(spec: str):
    tags, _, n = spec.rpartition(":")
    if not tags or not n.strip().isdigit():
        sys.exit(f'Block "{spec}" must look like "tags:taps", e.g. "near=A:5"')
    return tags.strip(), int(n)


def finish(test_dir: Path, test_id: str, discs: str | None = None) -> None:
    print(f"\n{LINE}\nMaking plots for {test_dir.name} ...")
    if any((test_dir / "data").glob("evt_*.npz")):
        from analysis import double_tap
        lines = double_tap.make(test_dir)
        if sorted(cm.test_discs(test_dir)) == list("ABC"):
            try:
                lines += ang.make_double(test_dir)
            except Exception as e:               # never lose a test because of the angle plot
                lines.append(f"angle analysis failed: {e!r}")
    else:
        lines = standard_plots.make(test_dir, discs)
        if sorted(discs or cm.test_discs(test_dir)) == list("ABC"):
            try:
                lines += ang.make(test_dir)
            except Exception as e:               # never lose a test because of the angle plot
                lines.append(f"angle analysis failed: {e!r}")
    try:
        import build_workbook
        build_workbook.build()
        wb = "workbook refreshed"
    except Exception as e:                       # never lose a test because of the workbook
        wb = f"workbook NOT refreshed ({e!r})"
    msg = "\n".join([f"{test_id} {test_dir.name[5:]} - summary"] + [f"  {l}" for l in lines])
    print(f"{LINE}\n{msg}\n{LINE}")
    print(f"Saved in {test_dir}  |  {wb}"
          + ("  |  summary copied to clipboard" if to_clipboard(msg) else ""))


def sweep_blocks(args) -> list:
    """--sweep STEP: one block per STEP deg from 0 (towards A), one full circle per --dist."""
    extra = f" {args.tags}" if args.tags else ""
    return [(f"angle={a} dist={d:g} tool={args.tool}{extra}", args.taps)
            for d in args.dist for a in range(0, 360, args.sweep)]


def run(args) -> None:
    blocks = [parse_block(s) for s in args.blocks]
    if not blocks and args.sweep:
        blocks = sweep_blocks(args)
    discs = "".join(c for c in (args.discs or "ABC").upper() if c in CHANNELS) or "ABC"
    test_id = cm.next_test_id()
    test_dir = cm.RESEARCH / f"{test_id}_{args.name}"
    (test_dir / "data").mkdir(parents=True)
    config = args.config or cm.newest_config()

    try:
        pico = PicoLink(upload=not args.no_upload)
    except PicoError as e:
        test_dir.joinpath("data").rmdir()
        test_dir.rmdir()
        sys.exit(f"ERROR: {e}")

    man = cm.Manifest(test_dir / cm.TAPS, ["near"])
    n_caps = 0
    try:
        cfg = pico.configure(args.pre, args.post, args.thr)
        info = [f"# {test_id} {args.name}", "",
                f"- date: {datetime.now():%Y-%m-%d %H:%M}",
                f"- setup: {config}",
                f"- command: `py tap.py {' '.join(sys.argv[1:])}`",
                f"- blocks: " + ("; ".join(f"{t} x{n}" for t, n in blocks) if blocks else "entered live"),
                f"- discs: {discs}",
                f"- capture: {cfg['fs_agg'] / 3 / 1e3:.1f} kS/s per disc, pre {cfg['pre_ms']:g} ms, "
                f"post {cfg['post_ms']:g} ms, trigger {cfg['thr_mv']:g} mV, "
                + ("armed by Enter before every tap" if args.enter else f"re-arms {REARM_S:g} s after each tap"),
                f"- code: {cm.code_version()} | {pico.banner.replace('READY ', '')} | metrics v2", ""]
        (test_dir / "info.md").write_text("\n".join(info), encoding="utf-8")
        print(f"\n{LINE}\n{test_id} {args.name}  (setup {config})  discs {discs}, trigger {cfg['thr_mv']:g} mV, "
              f"pre {cfg['pre_ms']:g} / post {cfg['post_ms']:g} ms\n{LINE}")

        def one_block(bno: int, tags_text: str, n_plan: int) -> bool:
            """Returns False if the user wants to stop the whole test."""
            nonlocal n_caps
            tags = cm.parse_tags(tags_text)
            near = tags.get("near", "").upper()
            true_ang = cm.fnum(tags.get("angle"))
            print(f"\nBlock {bno}: {tags_text}  -  {n_plan} taps. Tap once per ARMED.")
            if true_ang == true_ang:
                print(f"   tap at {true_ang:g} deg, {tags.get('dist', '?')} cm from the triangle centre "
                      f"(0 = towards A, anticlockwise from above: B 120, C 240)")
            got = 0
            while got < n_plan:
                if args.enter:
                    s = input(f"   {got}/{n_plan}  Enter = arm | s = skip rest of block | q = stop test: ").strip().lower()
                    if s == "q":
                        return False
                    if s == "s":
                        return True
                pico.arm()
                print("   ARMED - tap now   (any key = pause)", end="", flush=True)
                cap = pico.wait_capture(cancel=key_pressed)
                if cap is None:
                    s = input("\r   paused. Enter = carry on | s = skip rest of block | q = stop test: ").strip().lower()
                    if s == "q":
                        return False
                    if s == "s":
                        return True
                    continue
                n_caps += 1
                cm.save_capture(test_dir / "data" / f"cap_{n_caps:04d}.npz", cap, n_caps)
                m = cm.capture_metrics(cap.adc, cap.fs_per_channel, cap.skew_us, cap.trigger_index,
                                       discs=discs)
                row = {"capture_id": n_caps, "timestamp": cap.timestamp, "block": bno, "tags": tags_text,
                       "trigger_ch": CHANNELS[cap.trigger_channel],
                       "fifo_overflow": int(cap.fifo_overflow), "ring_overrun": int(cap.ring_overrun), **m}
                if cap.fifo_overflow or cap.ring_overrun:
                    row["flag"] = "bad"
                for k, v in tags.items():
                    row[cm.TAG_TO_COLUMN.get(k, k)] = v
                man.add(row)
                ok = m["quality"] == "ok" and not row.get("flag")
                if ok:
                    got += 1
                pk = " ".join(f"{c} {m[f'peak_mV_{c}']:3.0f}" for c in CHANNELS if c in discs)
                mark = ""
                if near in CHANNELS and ok:
                    mark = "  OK" if m["first_ch"] == near else "  X "
                status = f"{got:2d}/{n_plan}" if ok else " -- "
                why = {"not_quiet": "something was moving before the tap (noise over 5 mV), tap again",
                       "no_onset": "no tap onset found, tap again"}.get(m["quality"], "capture error")
                ang_txt = ""
                if ok and sorted(discs) == list("ABC"):
                    est, sp = ang.estimate(m["onset_us_A"], m["onset_us_B"], m["onset_us_C"],
                                           side_cm=ang.side_from_tags(tags_text))
                    if est == est:
                        ang_txt = f"  angle {est:3.0f} deg"
                        if true_ang == true_ang:
                            ang_txt += f" (err {ang.ang_err(est, true_ang):+4.0f})"
                        ang_txt += f"  speed {sp:5.0f} m/s"
                print(f"\r   {status}  cap_{n_caps:04d}  first: {m['first_ch'] or '?'}{mark}{ang_txt}   (peak {pk} mV)"
                      + ("" if ok else f"   not counted: {why}") + " " * 4)
                if got < n_plan and not args.enter:
                    time.sleep(REARM_S)
            return True

        if blocks:
            for i, (t, n) in enumerate(blocks, 1):
                if not one_block(i, t, n):
                    break
        else:
            i = 0
            while True:
                t = input("\nTags for the next block (Enter = finish): ").strip()
                if not t:
                    break
                n = input("   how many taps? [10]: ").strip()
                i += 1
                if not one_block(i, t, int(n) if n.isdigit() else 10):
                    break
    except KeyboardInterrupt:
        print("\nStopped.")
    except PicoError as e:
        print(f"\nERROR: {e}")
    finally:
        pico.close()

    if n_caps == 0:
        print("No taps captured.")
        return
    finish(test_dir, test_id)


def run_double(args) -> None:
    from analysis import double_tap
    blocks = [parse_block(s) for s in args.blocks]
    if not blocks and args.sweep:
        blocks = sweep_blocks(args)          # --taps = double taps per spot
    discs = "".join(c for c in (args.discs or "ABC").upper() if c in CHANNELS) or "ABC"
    thr = args.thr if args.thr is not None else DOUBLE_DEFAULTS["thr"]
    pre = args.pre if args.pre is not None else DOUBLE_DEFAULTS["pre"]
    post = args.post if args.post is not None else DOUBLE_DEFAULTS["post"]
    test_id = cm.next_test_id()
    test_dir = cm.RESEARCH / f"{test_id}_{args.name}"
    (test_dir / "data").mkdir(parents=True)
    config = args.config or cm.newest_config()

    try:
        pico = PicoLink(upload=not args.no_upload)
    except PicoError as e:
        test_dir.joinpath("data").rmdir()
        test_dir.rmdir()
        sys.exit(f"ERROR: {e}")

    log = double_tap.EventLog(test_dir / double_tap.EVENTS, discs)
    n_ev = 0
    try:
        cfg = pico.configure(pre, post, thr)
        dcfg = pico.configure_double(args.gap, args.rearm, args.env, args.quiet, args.min_gap)
        free, used = pico.mem()
        cm.write_json(test_dir / double_tap.SETTINGS, {**cfg, **dcfg, "discs": discs})
        info = [f"# {test_id} {args.name}", "",
                f"- date: {datetime.now():%Y-%m-%d %H:%M}",
                f"- setup: {config}",
                f"- command: `py tap.py {' '.join(sys.argv[1:])}`",
                f"- mode: double tap (one ARMED = one double tap); discs used: {discs}",
                f"- blocks: " + ("; ".join(f"{t} x{n}" for t, n in blocks) if blocks else "entered live"),
                f"- capture: {cfg['fs_agg'] / 3 / 1e3:.1f} kS/s per disc, snapshots pre {cfg['pre_ms']:g} / "
                f"post {cfg['post_ms']:g} ms around each tap; trigger on fast rises (sample minus the mean of "
                f"the previous 2 ms) above {cfg['thr_mv']:g} mV for 3 samples in a row",
                f"- double tap: 2nd tap {dcfg['min_gap_ms']:g}-{dcfg['gap_ms']:g} ms after tap 1; ringing 'died' once "
                f"every disc < {dcfg['rearm_pct']:g} % of the trigger for {dcfg['quiet_ms']:g} ms (report only); "
                f"envelope {dcfg['env_ms']:g} ms",
                f"- sharpness gate: " + (f"tap 1 must exceed {args.sharp_gate:g} mV above {SHARP_HP_HZ:g} Hz within "
                                         f"{SHARP_WIN_MS:g} ms of the trigger, otherwise flagged bad and not counted"
                                         if args.sharp_gate > 0 else "off"),
                f"- code: {cm.code_version()} | {pico.banner.replace('READY ', '')} | Pico heap free {free // 1024} KB",
                ""]
        (test_dir / "info.md").write_text("\n".join(info), encoding="utf-8")
        print(f"\n{LINE}\n{test_id} {args.name}  (setup {config})  DOUBLE-TAP mode, discs {discs}, "
              f"fast-rise trigger {cfg['thr_mv']:g} mV, tap 2 {dcfg['min_gap_ms']:g}-{dcfg['gap_ms']:g} ms after tap 1"
              f"  (Pico heap free {free // 1024} KB)\n{LINE}")

        def one_block(bno: int, tags_text: str, n_plan: int) -> bool:
            nonlocal n_ev
            tags = cm.parse_tags(tags_text)
            true_ang = cm.fnum(tags.get("angle"))
            side = ang.side_from_tags(tags_text)
            print(f"\nBlock {bno}: {tags_text}  -  {n_plan} double taps. One DOUBLE tap per ARMED.")
            if true_ang == true_ang:
                print(f"   double tap at {true_ang:g} deg, {tags.get('dist', '?')} cm from the triangle centre "
                      f"(0 = towards A, anticlockwise from above: B 120, C 240)")
            got = 0
            while got < n_plan:
                pico.arm_double()
                print("   ARMED - double tap now   (any key = pause)", end="", flush=True)
                d = pico.wait_double(cancel=key_pressed)
                if d is None:
                    s = input("\r   paused. Enter = carry on | s = skip rest of block | q = stop test: ").strip().lower()
                    if s == "q":
                        return False
                    if s == "s":
                        return True
                    continue
                n_ev += 1
                double_tap.save_event(test_dir / "data" / f"evt_{n_ev:04d}.npz", d, n_ev)
                e = double_tap.load_event(test_dir / "data" / f"evt_{n_ev:04d}.npz")
                row = double_tap.event_metrics(e, discs)
                row.update(block=bno, tags=tags_text)
                bad = d.tap1.fifo_overflow or d.tap1.ring_overrun
                if bad:
                    row["flag"] = "bad"
                sharp = sharp_peak_mv(e) if args.sharp_gate > 0 and not bad else float("nan")
                rejected = sharp == sharp and sharp < args.sharp_gate
                if rejected:
                    row["flag"] = "bad"
                    row["note"] = (f"rejected live: no sharp onset ({sharp:.0f} mV above "
                                   f"{SHARP_HP_HZ:g} Hz < gate {args.sharp_gate:g})")
                log.add(row)
                if rejected:
                    print(f"\r    --   evt_{n_ev:04d}  REJECTED - no sharp onset ({sharp:.0f} mV above "
                          f"{SHARP_HP_HZ / 1000:g} kHz, gate {args.sharp_gate:g}): footstep/knock? not counted" + " " * 8)
                    time.sleep(REARM_S)
                    continue
                if not bad:
                    got += 1
                rearm = f"ringing died {d.rearm_ms:.0f} ms" if d.rearm_ms == d.rearm_ms else "ringing never died"
                if d.max_lag_ms == d.max_lag_ms:
                    rearm += f" | Pico lag max {d.max_lag_ms:.0f} of 51 ms"
                if d.is_double:
                    what = f"DOUBLE  gap {d.gap_ms:5.0f} ms"
                    firsts = f"first: tap1 {row.get('t1_first') or '?'}, tap2 {row.get('t2_first') or '?'}"
                else:
                    what = f"single  (no 2nd tap {args.min_gap:g}-{args.gap:g} ms after tap 1)"
                    firsts = f"first: tap1 {row.get('t1_first') or '?'}"
                status = f"{got:2d}/{n_plan}" if not bad else " -- "
                if sorted(discs) == list("ABC"):
                    angs = []
                    for k in (1, 2):
                        if row.get(f"t{k}_quality") != "ok":
                            continue
                        est, _ = ang.tap_estimate([cm.fnum(row.get(f"t{k}_onset_us_{c}")) for c in CHANNELS], side)
                        if est == est:
                            txt = f"tap{k} {est:3.0f}"
                            if true_ang == true_ang:
                                txt += f" ({ang.ang_err(est, true_ang):+4.0f})"
                            angs.append(txt)
                    if angs:
                        firsts += " | angle " + ", ".join(angs)
                print(f"\r   {status}  evt_{n_ev:04d}  {what}  | {rearm} | {firsts}"
                      + ("   capture error, not counted" if bad else "") + " " * 4)
                if got < n_plan:
                    time.sleep(REARM_S)
            return True

        if blocks:
            for i, (t, n) in enumerate(blocks, 1):
                if not one_block(i, t, n):
                    break
        else:
            i = 0
            while True:
                t = input("\nTags for the next block (Enter = finish): ").strip()
                if not t:
                    break
                n = input("   how many double taps? [10]: ").strip()
                i += 1
                if not one_block(i, t, int(n) if n.isdigit() else 10):
                    break
    except KeyboardInterrupt:
        print("\nStopped.")
    except PicoError as e:
        print(f"\nERROR: {e}")
    finally:
        pico.close()

    if n_ev == 0:
        print("No events captured.")
        return
    finish(test_dir, test_id)


def main():
    ap = argparse.ArgumentParser(description="Run a Double Tap test.", usage=__doc__)
    ap.add_argument("name", nargs="?", help="short test name, e.g. balance")
    ap.add_argument("blocks", nargs="*", help='blocks as "tags:taps"')
    ap.add_argument("--thr", type=float, default=None,
                    help="trigger threshold, mV (default 30; double mode 15, applied to fast rises)")
    ap.add_argument("--pre", type=float, default=None, help="pre-trigger, ms (default 20; double mode 10)")
    ap.add_argument("--post", type=float, default=None, help="post-trigger, ms (default 30; double mode 15)")
    ap.add_argument("--double", action="store_true", help="double-tap mode (one ARMED = one double tap)")
    ap.add_argument("--gap", type=float, default=400, help="double mode: max gap tap 1 -> tap 2, ms")
    ap.add_argument("--min-gap", type=float, default=100, help="double mode: min gap tap 1 -> tap 2, ms")
    ap.add_argument("--rearm", type=float, default=50, help="double mode: 'ringing died' level, %% of the trigger")
    ap.add_argument("--env", type=float, default=450, help="double mode: envelope length, ms (>= gap + post + 10)")
    ap.add_argument("--quiet", type=float, default=5, help="double mode: quiet time for 'ringing died', ms")
    ap.add_argument("--sharp-gate", type=float, default=0,
                    help="double mode: reject events whose tap 1 has less than this many mV above 2 kHz "
                         "(footsteps); 0 = off (default). Pen taps: 50")
    ap.add_argument("--discs", default=None, help="discs plugged in, e.g. AB (default ABC; with --replot: "
                                                 "record them for that test)")
    ap.add_argument("--config", help="setup ID (default: newest in research/setups.md)")
    ap.add_argument("--sweep", type=int, metavar="STEP", help="angle sweep: one block per STEP deg from 0 "
                                                             "(0 = towards A), used when no blocks are given")
    ap.add_argument("--taps", type=int, default=5, help="--sweep: taps per angle (default 5)")
    ap.add_argument("--dist", type=float, nargs="+", default=[15],
                    help="--sweep: distance(s) from the triangle centre, cm; several = one full circle per distance")
    ap.add_argument("--tool", default="pen", help="--sweep: tool tag (default pen)")
    ap.add_argument("--tags", default="", help='--sweep: extra tags on every block, e.g. "mount_a=102g"')
    ap.add_argument("--enter", action="store_true",
                    help="single-tap mode: wait for Enter before arming each tap (time to settle a bouncing "
                         "pen, or change the setup at the start of a block)")
    ap.add_argument("--no-upload", action="store_true", help="skip the firmware upload")
    ap.add_argument("--replot", metavar="T###", help="re-make plots/summary of an existing test")
    args = ap.parse_args()
    if args.replot:
        d = cm.find_test_dir(args.replot)
        finish(d, args.replot.upper(), args.discs)
    elif args.name and args.double:
        run_double(args)
    elif args.name:
        if args.thr is None:
            args.thr = DEFAULTS["thr"]
        if args.pre is None:
            args.pre = DEFAULTS["pre"]
        if args.post is None:
            args.post = DEFAULTS["post"]
        run(args)
    else:
        print(__doc__)


if __name__ == "__main__":
    main()

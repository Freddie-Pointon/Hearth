"""live.py - the product loop, live: double tap around the puck -> the learned model estimates
the direction -> the LED arc glides there -> you say whether it points the right way.

    py C:\\IoT\\code\\live.py [--n 30] [--tags "tool=knuckle dist=12"] [--train T062 T063 T065]
                              [--thr 40] [--bright 60] [--glide 400] [--config C12]

Model: analysis/tap_model.py (random forest, 11 features per tap, both taps' probabilities summed,
"smooth angle" = probability-weighted circular mean of the trained spot angles), trained at start-up
on the knuckle double-tap tests T062 + T063 + T065 (T062 events 1-3 skipped: hand hit the cable).
Those were knuckle taps at 12 cm on this table with config C11, so this is a test of knuckle taps
on the same table, discs not moved.

Per double tap: capture (DARM, same settings as T062-T065) -> features -> model -> LED GLIDE to the
estimate (between events, never while armed - T067) -> you answer:
    y = right   (your tap is inside the lit arc: the 5 lit LEDs, about +/-30 deg)
    n = wrong
    x = don't count (your tap went wrong, hit a cable, ...)
    q = stop the test
A single tap (no 2nd tap 100-400 ms after the 1st) is ignored, as the product would. Any key while
ARMED pauses. The arc stays lit at the last direction while armed.

Saved in C:\\IoT\\research\\T###_<name>\\ : data\\ (evt_*.npz), events.csv, live.csv (estimate, answer,
timings per event), info.md, the standard double-tap plots. Summary printed and copied to the clipboard.
"""
from __future__ import annotations

import argparse
import csv
import sys
import time
from datetime import datetime
from pathlib import Path

import numpy as np

CODE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(CODE_DIR))

from analysis import common as cm                         # noqa: E402
from analysis import double_tap as dt                     # noqa: E402
from analysis import tap_model as tm                      # noqa: E402
from picolink import PicoError, PicoLink                  # noqa: E402
from tap import key_pressed, to_clipboard                 # noqa: E402

LINE = "-" * 72
SKIP = {"T062": (1, 2, 3)}          # T062 0-deg block: hand hit the cable (build log, 6 Dec)
LIVE_COLS = ["event_id", "timestamp", "est_deg", "spot_deg", "confidence", "answer",
             "model_ms", "glide_ms", "glide_frames", "rx_to_led_ms"]


def event_features(e: dict) -> list[list[float]]:
    """Same per-tap features as tap_model.load_test, for one live event."""
    out = []
    for k in (1, 2):
        adc = e[f"adc{k}"]
        if adc.shape[1] == 0:
            continue
        fs = e["fs_per_channel"]
        x = adc.astype(float) * cm.MV_PER_COUNT
        x -= x[:, :int(3e-3 * fs)].mean(axis=1)[:, None]
        tp = dict(y=tm.lowpass2k(x, fs), fs=fs, ti=e[f"trig{k}"], skew=e["skew_us"])
        try:
            out.append(tm.tap_features(tp))
        except Exception:
            pass
    return out


def train(ids):
    try:
        model = tm.make_model()
    except ImportError:
        sys.exit("scikit-learn is missing:  py -m pip install scikit-learn")
    X, Y, E = tm.load_many(ids, SKIP)
    model.fit(X, Y)
    return model, len(Y), len(set(E.tolist()))


def run(args) -> None:
    print(f"Training the tap model on {' + '.join(args.train)} ...")
    model, n_taps, n_train_ev = train(args.train)
    cls = model.classes_
    print(f"   {n_taps} taps from {n_train_ev} double taps, {len(cls)} trained spots: "
          + " ".join(str(int(c)) for c in cls))

    test_id = cm.next_test_id()
    test_dir = cm.RESEARCH / f"{test_id}_{args.name}"
    (test_dir / "data").mkdir(parents=True)
    try:
        pico = PicoLink(upload=not args.no_upload)
    except PicoError as e:
        (test_dir / "data").rmdir()
        test_dir.rmdir()
        sys.exit(f"ERROR: {e}")

    discs = "ABC"
    log = dt.EventLog(test_dir / dt.EVENTS, discs)
    live_rows: list[dict] = []
    live_csv = test_dir / "live.csv"

    def save_live():
        with open(live_csv, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=LIVE_COLS)
            w.writeheader()
            w.writerows(live_rows)

    n_ev = 0
    judged = 0
    try:
        cfg = pico.configure(10, 15, args.thr)
        dcfg = pico.configure_double(400, 50, 450, 5, 100)
        free, _ = pico.mem()
        cm.write_json(test_dir / dt.SETTINGS, {**cfg, **dcfg, "discs": discs})
        info = [f"# {test_id} {args.name}", "",
                f"- date: {datetime.now():%Y-%m-%d %H:%M}",
                f"- setup: {args.config}",
                f"- command: `py live.py {' '.join(sys.argv[1:])}`",
                f"- mode: LIVE product loop - double tap -> model -> LED glides to the estimate -> user judges "
                f"(y = tap inside the lit 5-LED arc, ~+/-30 deg; n = wrong; x = not counted); tags: {args.tags}",
                f"- model: tap_model random forest trained on {' + '.join(args.train)} (skip T062:1-3), "
                f"{n_taps} taps / {n_train_ev} double taps, spots {' '.join(str(int(c)) for c in cls)}; "
                "per double tap both taps' probabilities summed, smooth angle",
                f"- capture: {cfg['fs_agg'] / 3 / 1e3:.1f} kS/s per disc, snapshots pre {cfg['pre_ms']:g} / post "
                f"{cfg['post_ms']:g} ms; fast-rise trigger {cfg['thr_mv']:g} mV, 3 in a row; tap 2 "
                f"{dcfg['min_gap_ms']:g}-{dcfg['gap_ms']:g} ms after tap 1; envelope {dcfg['env_ms']:g} ms",
                f"- LED: arc at the last estimate while armed; glide {args.glide:g} ms between events; "
                f"brightness {args.bright:g}/255",
                f"- code: {cm.code_version()} | {pico.banner.replace('READY ', '')} | Pico heap free {free // 1024} KB",
                ""]
        (test_dir / "info.md").write_text("\n".join(info), encoding="utf-8")
        print(f"\n{LINE}\n{test_id} {args.name}  (setup {args.config})  LIVE product loop, {args.tags}\n{LINE}")
        print("Double tap anywhere around the puck. After each double tap the arc glides to the estimate.\n"
              "Answer: y = right (your tap is inside the lit arc) | n = wrong | x = don't count | q = stop")

        while judged < args.n:
            pico.arm_double()
            print(f"\n[{judged + 1}/{args.n}] ARMED - double tap now   (any key = pause)", end="", flush=True)
            d = pico.wait_double(cancel=key_pressed)
            t_rx = time.perf_counter()
            if d is None:
                s = input("\r   paused. Enter = carry on | q = stop test: ").strip().lower()
                if s == "q":
                    break
                continue
            n_ev += 1
            path = test_dir / "data" / f"evt_{n_ev:04d}.npz"
            dt.save_event(path, d, n_ev)
            e = dt.load_event(path)
            row = dt.event_metrics(e, discs)
            row.update(block=1, tags=args.tags)
            bad = d.tap1.fifo_overflow or d.tap1.ring_overrun
            if bad:
                row["flag"] = "bad"
            log.add(row)
            if bad:
                print(f"\r   evt_{n_ev:04d}  capture error (FIFO/ring overrun) - not used" + " " * 20)
                continue
            if not d.is_double:
                print(f"\r   evt_{n_ev:04d}  single tap - ignored (the product only reacts to a double tap)"
                      + " " * 10)
                continue

            t0 = time.perf_counter()
            feats = event_features(e)
            if not feats:
                print(f"\r   evt_{n_ev:04d}  no usable tap snapshot - ignored" + " " * 20)
                continue
            p = model.predict_proba(np.array(feats)).sum(axis=0)
            p = p / p.sum()
            est = tm.smooth_angle(cls, p)
            spot = int(cls[p.argmax()])
            model_ms = (time.perf_counter() - t0) * 1000
            reply = pico.led("GLIDE", int(round(est)) % 360, args.glide, args.bright).split()
            t_led = time.perf_counter()
            frames, glide_us = (int(reply[3]), int(reply[4])) if len(reply) >= 5 else (0, 0)
            print(f"\r   evt_{n_ev:04d}  DOUBLE gap {d.gap_ms:4.0f} ms  ->  {est:5.1f} deg  "
                  f"(nearest trained spot {spot}, p = {p.max():.2f})" + " " * 6)
            while True:
                a = input("   right direction?  y / n / x / q: ").strip().lower()
                if a in ("y", "n", "x", "q"):
                    break
            if a == "q":
                break
            answer = {"y": "right", "n": "wrong", "x": "not counted"}[a]
            live_rows.append(dict(event_id=n_ev, timestamp=datetime.now().isoformat(timespec="seconds"),
                                  est_deg=f"{est:.1f}", spot_deg=spot, confidence=f"{p.max():.3f}",
                                  answer=answer, model_ms=f"{model_ms:.1f}", glide_ms=f"{glide_us / 1000:.0f}",
                                  glide_frames=frames, rx_to_led_ms=f"{(t_led - t_rx) * 1000:.0f}"))
            save_live()
            if a in ("y", "n"):
                judged += 1
    except KeyboardInterrupt:
        print("\nStopped.")
    except PicoError as e:
        print(f"\nERROR: {e}")
    finally:
        try:
            pico.led("OFF")
        except Exception:
            pass
        pico.close()

    if n_ev == 0:
        print("No events captured.")
        return
    finish(test_dir, test_id, live_rows)


def summary_lines(rows: list[dict], test_dir: Path) -> list[str]:
    ev = list(csv.DictReader(open(test_dir / dt.EVENTS, newline="", encoding="utf-8"))) \
        if (test_dir / dt.EVENTS).exists() else []
    right = [r for r in rows if r["answer"] == "right"]
    wrong = [r for r in rows if r["answer"] == "wrong"]
    n = len(right) + len(wrong)
    lines = [f"{len(ev)} events captured; {n} double taps judged: right {len(right)}/{n}"
             + (f" ({100 * len(right) / n:.0f} %)" if n else "")
             + f"; not counted {sum(r['answer'] == 'not counted' for r in rows)}"]
    if wrong:
        lines.append("wrong (event: estimate deg): " + ", ".join(f"{r['event_id']}: {float(r['est_deg']):.0f}"
                                                                  for r in wrong))
    if rows:
        f = lambda k: np.median([float(r[k]) for r in rows])
        lines.append(f"timing (median): model {f('model_ms'):.0f} ms | glide {f('glide_ms'):.0f} ms | "
                     f"capture received -> arc arrived {f('rx_to_led_ms'):.0f} ms (the capture itself arrives "
                     f"after the {dt.read_settings(test_dir).get('env_ms', 450):g} ms envelope)")
        lines.append("confidence (max class probability, median): right "
                     + (f"{np.median([float(r['confidence']) for r in right]):.2f}" if right else "-")
                     + " | wrong " + (f"{np.median([float(r['confidence']) for r in wrong]):.2f}" if wrong else "-"))
    return lines


def finish(test_dir: Path, test_id: str, rows: list[dict] | None = None) -> None:
    print(f"\n{LINE}\nSummarising {test_dir.name} ...")
    if rows is None:
        p = test_dir / "live.csv"
        rows = list(csv.DictReader(open(p, newline="", encoding="utf-8"))) if p.exists() else []
    lines = summary_lines(rows, test_dir)
    try:
        lines += dt.make(test_dir)
    except Exception as e:
        lines.append(f"double-tap plots failed: {e!r}")
    info = test_dir / "info.md"
    text = info.read_text(encoding="utf-8") if info.exists() else f"# {test_dir.name}\n"
    text = text.split("\n## Summary (automatic)")[0].rstrip() + "\n\n## Summary (automatic)\n" \
        + "\n".join(f"- {l}" for l in lines) + "\n"
    info.write_text(text, encoding="utf-8")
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
    ap = argparse.ArgumentParser(description="Live product loop with LED feedback.", usage=__doc__)
    ap.add_argument("--name", default="live_knuckle")
    ap.add_argument("--n", type=int, default=30, help="double taps to judge (default 30)")
    ap.add_argument("--tags", default="tool=knuckle dist=12", help='tags saved with every event')
    ap.add_argument("--train", nargs="+", default=["T062", "T063", "T065"], help="tests to train the model on")
    ap.add_argument("--thr", type=float, default=40.0, help="fast-rise trigger, mV (default 40, as T062-T065)")
    ap.add_argument("--bright", type=float, default=60.0, help="LED brightness 0-255 (cap 80)")
    ap.add_argument("--glide", type=float, default=400.0, help="glide time, ms (default 400)")
    ap.add_argument("--config", default="C12")
    ap.add_argument("--no-upload", action="store_true", help="skip the firmware upload")
    ap.add_argument("--replot", metavar="T###", help="re-summarise an existing live test")
    args = ap.parse_args()
    if args.replot:
        finish(cm.find_test_dir(args.replot), args.replot.upper())
    else:
        run(args)


if __name__ == "__main__":
    main()

"""
puck_bridge.py - Phone link, step 3: the puck as a networked tap source (DESE71003)

Owns the Pico's USB port. Runs the same double-tap capture and plain TDOA direction finding as
T099 (tap.py --double --thr 30 --min-gap 180 --sharp-gate 50, onset v3, analysis/angle.py).

Order of events for a double tap (the LED is the cue to start speaking, so the right mic must be
live before it moves):
  1. the tap is posted to the phone-link server (http://127.0.0.1:8000/api/tap); the server picks
     the phone, switches the audio, and replies (step 5 - until then it replies straight away)
  2. the bridge waits for that reply for at most --ack-timeout (default 1.5 s; was 0.3 s before the
     server's motion selection, which waits up to 1 s for the phones' motion samples)
  3. the LED arc moves to the direction - on the reply, or when the wait runs out
So in normal use the mic is switched before the cue, and if the server or network fails the LED
still works, just without a mic switch. Each tap records which of the two happened.

Modes (13 Dec 2026): a double tap on one of Hearth's feet (T101 rule: one disc dominates both taps)
is not a speaker cue - it steps the LED mode (the ring shows n dots for mode n, then the arc returns).
Mode 1 "quiet": the usual arc. Mode 2 "confidence": the arc is narrow when the two taps' directions
agree and wide when they don't (needs firmware cap-1.8). Mode 3 "balance": the ring is a pie of each
phone's share of selected time, in the phones' colours, the current speaker's slice brightest; it is
redrawn after every double tap (firmware cap-1.9 SLOTS; the server sends the shares in its reply).
Mode 4 "voice" (firmware cap-2.1): the speaker's loudness (server /api/live) sets the arc's width, eased
slowly; their speech beats (server beats.py) give soft brightness swells. The Pico animates the glow itself while
waiting for a tap and takes beats as single characters that don't stop it listening; from tap 1 until
the capture is sent the ring is frozen, so LED writes never land inside a recorded tap. The mode is sent to the server with every tap
and heartbeat, so the dashboard shows it.

Single taps (no 2nd tap 180-400 ms after the 1st) are sent too, marked kind=single, for
calibration; the LED ignores them and the bridge does not wait. While a phone is calibrating the
server replies led=false, so calibration double taps don't move the LED either. Taps the sharpness gate rejects
(footsteps, knocks) are logged but not sent. A heartbeat is posted every 5 s when idle so the
dashboard can show whether the puck is connected.

    py C:\\IoT\\code\\phone_link\\puck_bridge.py [--no-upload] [--no-led] [--ack-timeout 1.5]
                                                  [--server http://127.0.0.1:8000] [--thr 30] [--sharp-gate 50]

Saves every event in phone_link\\logs\\puck_<time>\\ : data\\evt_####.npz (raw), events.csv
(standard double-tap metrics, same columns as the research tests), taps.csv (direction, server
reply and timing of every tap that was sent), double.json (settings). Ctrl+C to stop.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import queue
import sys
import threading
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
CODE_DIR = HERE.parent
sys.path.insert(0, str(CODE_DIR))

from analysis import angle as ang                         # noqa: E402
from analysis import common as cm                         # noqa: E402
from analysis import double_tap as dt                     # noqa: E402
from picolink import CHANNELS, PicoError, PicoLink        # noqa: E402
from tap import sharp_peak_mv                             # noqa: E402

LOG_DIR = HERE / "logs"
DISCS = "ABC"
HEARTBEAT_S = 5.0
TAP_COLS = ["event_id", "t_rx", "kind", "angle_deg", "tap1_deg", "tap2_deg", "disagree_deg",
            "gap_ms", "sharp_mV", "process_ms", "led_trigger", "ack_ms", "selected", "led_ms",
            "mode", "led_width", "foot", "foot_score"]

# Hearth's LED modes (13 Dec 2026). A double tap on one of Hearth's feet steps to the next mode.
MODES = {1: "quiet", 2: "confidence", 3: "balance", 4: "voice"}
# Foot gesture (T101): the same disc is the largest in both taps, and largest / second-largest
# (geometric mean over both taps) >= FOOT_SCORE. T101: feet 2.58-6.40, table 1.05-1.78.
FOOT_SCORE = 2.15
FOOT_MIN_MV = 300.0          # tap 1's largest peak must reach this (T101 feet >= 388 mV)
MODE_SHOW_S = 1.5            # how long the ring shows the new mode number
# Arc width (firmware cap-1.8, 1/256 LED; 768 = 5 lit LEDs as before)
WIDTH_FIXED = 768
WIDTH_NARROW, WIDTH_WIDE = 384, 1152      # ~3 and ~9 lit LEDs
AGREE_TIGHT, AGREE_LOOSE = 3.0, 20.0      # deg between the two taps' directions -> narrow ... wide


def foot_gesture(row: dict, is_double: bool):
    """(foot letter, score) if this double tap was on one of Hearth's feet (T101 rule), else (None, score)."""
    if not is_double:
        return None, float("nan")
    tops, ratios, top1 = [], [], 0.0
    for k in (1, 2):
        p = [cm.fnum(row.get(f"t{k}_peak_mV_{c}")) for c in DISCS]
        if any(v != v for v in p):
            return None, float("nan")
        order = sorted(range(3), key=lambda i: p[i], reverse=True)
        tops.append(DISCS[order[0]])
        ratios.append(p[order[0]] / max(p[order[1]], 1.0))
        if k == 1:
            top1 = p[order[0]]
    score = math.sqrt(ratios[0] * ratios[1])
    if tops[0] == tops[1] and score >= FOOT_SCORE and top1 >= FOOT_MIN_MV:
        return tops[0], score
    return None, score


# Voice glow (mode 4, firmware cap-2.1): loudness sets the arc's width (eased over ~0.3 s), speech beats
# give soft brightness swells (cap-2.0 had it the other way round - beats widening the arc felt jittery).
# The Pico animates it itself while waiting for a tap and takes the beats as single characters
# that do not stop it listening ('~' = beat, 'a'..'p' = loudness step), so there are no gaps.
GLOW_POLL_S = 0.03           # how often beats and level are fetched from the server (local, ~2 ms)
GLOW_PUMP_S = 0.02           # how often waiting characters are sent to the Pico while it listens
GLOW_BASE_W = 512            # arc width in silence (~3 lit LEDs); loudness widens it on the Pico
GLOW_BASE_B = 36             # base brightness (0-80); each speech beat adds a soft swell on the Pico
GLOW_STEPS = (0, 12)         # loudness steps used for quiet .. loud speech (12 of 15 ~ 9 lit LEDs)
GLOW_HYST = 2                # width only changes when the level moves >= 2 steps (calmer)
GLOW_LEVEL_K = 0.15          # per poll: loudness smoothed over ~200 ms before it sets the width


class Glow(threading.Thread):
    """Fetches the selected phone's speech beats and level from the server; the main thread sends
    them to the Pico (pump) while it waits for a tap. Never cancels the Pico's wait."""

    def __init__(self, base_url: str, floor_db: float, top_db: float):
        super().__init__(daemon=True)
        self.url = base_url.rstrip("/") + "/api/live"
        self.opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        self.floor, self.top = floor_db, top_db
        self.lock = threading.Lock()
        self.active = False           # set by the main loop (mode 4 with a speaker)
        self.who = None
        self.seen = 0                 # server beat count already handled
        self.beats = 0                # beats waiting to be sent
        self.step = GLOW_STEPS[0]
        self.lv = None                # level smoothed over ~200 ms (width follows loudness, not syllables)
        self.sent_step = None
        self.beats_sent = 0
        self.steps_sent = 0

    def run(self) -> None:
        while True:
            time.sleep(GLOW_POLL_S)
            if not self.active:
                continue
            try:
                with self.opener.open(self.url, timeout=0.5) as r:
                    live = json.loads(r.read())
            except Exception:
                continue
            n, db = int(live.get("beats") or 0), live.get("speech_db")
            if db is None:
                self.lv = None
            else:
                self.lv = db if self.lv is None else self.lv + GLOW_LEVEL_K * (db - self.lv)
            u = 0.0 if self.lv is None else min(1.0, max(0.0, (self.lv - self.floor) / (self.top - self.floor)))
            with self.lock:
                if live.get("id") != self.who:              # new speaker: start counting from now
                    self.who, self.seen = live.get("id"), n
                self.beats = min(3, self.beats + max(0, n - self.seen))
                self.seen = n
                self.step = int(round(GLOW_STEPS[0] + u * (GLOW_STEPS[1] - GLOW_STEPS[0])))

    def restart(self) -> None:
        """The arc was just (re)drawn with LED GLOW: resend the level, drop old beats."""
        with self.lock:
            self.beats, self.sent_step = 0, None

    def pump(self, pico) -> bool:
        """Called by picolink while waiting for a tap: send waiting beats / level change. Returns False
        (never cancel)."""
        if not self.active:
            return False
        with self.lock:
            out = "~" * self.beats
            self.beats_sent += self.beats
            self.beats = 0
            if self.sent_step is None or abs(self.step - self.sent_step) >= GLOW_HYST:
                out += chr(97 + self.step)
                self.sent_step = self.step
                self.steps_sent += 1
        if out:
            pico.ser.write(out.encode())
        return False


PIE_SLOTS = 24               # the ring's LEDs, in angle order (firmware cap-1.9 SLOTS)
PIE_DIM = 0.3                # other people's slices, relative to the current speaker's


def pie_hex(bal: dict, bright: float):
    """Balance pie for LED SLOTS (24 colours, slot i at i*15 deg): the server's layout puts each phone's
    slice of selected time facing that phone where its direction is known; the current speaker's slice
    is brightest. None if nobody has been selected yet."""
    phones = {p["id"]: p for p in (bal or {}).get("phones", [])}
    layout = (bal or {}).get("layout") or []
    if not layout:
        return None
    slots = ["000000"] * PIE_SLOTS
    for item in layout:
        p = phones.get(item["id"])
        if p is None:
            continue
        f = bright / 255 * (1.0 if p.get("selected") else PIE_DIM)
        r, g, bl = (min(255, int(round(c * f))) for c in p.get("led", (180, 180, 180)))
        for k in range(item["n"]):
            slots[(item["start"] + k) % PIE_SLOTS] = "%02X%02X%02X" % (r, g, bl)
    return "".join(slots)


def arc_width(mode: int, disagree: float) -> int:
    """Mode 1: the usual fixed arc. Mode 2: narrow when the two taps agree, wide when they don't
    (or when only one tap gave a direction)."""
    if mode != 2:
        return WIDTH_FIXED
    if disagree != disagree:
        return WIDTH_WIDE
    u = min(1.0, max(0.0, (disagree - AGREE_TIGHT) / (AGREE_LOOSE - AGREE_TIGHT)))
    return int(round(WIDTH_NARROW + u * (WIDTH_WIDE - WIDTH_NARROW)))


def circ_mean(angles) -> float:
    s = sum(math.sin(math.radians(a)) for a in angles)
    c = sum(math.cos(math.radians(a)) for a in angles)
    return round(math.degrees(math.atan2(s, c)), 6) % 360.0   # round first: -1e-14 -> 0, not 360


def clean(x, nd=1):
    """Round finite numbers for JSON; NaN/inf -> None."""
    try:
        x = float(x)
    except (TypeError, ValueError):
        return None
    return round(x, nd) if math.isfinite(x) else None


def fmt(x, nd=1):
    return "" if x is None or x != x else f"{x:.{nd}f}"


class Reply:
    """Filled in by the sender thread when the server answers (or the post fails)."""

    def __init__(self):
        self.done = threading.Event()
        self.ok = False
        self.data: dict = {}


class Sender(threading.Thread):
    """Posts taps to the server from its own thread, plus a heartbeat when idle."""

    def __init__(self, base_url: str):
        super().__init__(daemon=True)
        self.url = base_url.rstrip("/") + "/api/tap"
        self.q: queue.Queue = queue.Queue(maxsize=200)
        self.reachable = None
        self.state: dict = {}                     # sent with every heartbeat (e.g. Hearth's mode)
        # no proxy for the laptop itself, whatever the Windows proxy settings say
        self.opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

    def send(self, obj: dict) -> Reply:
        r = Reply()
        try:
            self.q.put_nowait((obj, r))
        except queue.Full:
            r.done.set()
        return r

    def _post(self, obj: dict, reply: Reply | None) -> None:
        req = urllib.request.Request(self.url, data=json.dumps(obj).encode(),
                                     headers={"Content-Type": "application/json"}, method="POST")
        try:
            with self.opener.open(req, timeout=2.0) as resp:
                body = resp.read()
            if reply is not None:
                try:
                    reply.data = json.loads(body)
                except ValueError:
                    reply.data = {}
                reply.ok = True
            if self.reachable is not True:
                print("   [server] connected - taps are being shared")
            self.reachable = True
        except Exception as e:
            if self.reachable is not False:
                print(f"   [server] not reachable ({e.__class__.__name__}) - LED still works, "
                      "taps not shared until it is back")
            self.reachable = False
        finally:
            if reply is not None:
                reply.done.set()

    def run(self) -> None:
        while True:
            try:
                obj, reply = self.q.get(timeout=HEARTBEAT_S)
            except queue.Empty:
                obj, reply = {"kind": "heartbeat", "t": time.time(), **self.state}, None
            self._post(obj, reply)


def run(args) -> None:
    out = LOG_DIR / f"puck_{time.strftime('%Y%m%d_%H%M%S')}"
    (out / "data").mkdir(parents=True)
    try:
        pico = PicoLink(upload=not args.no_upload)
    except PicoError as e:
        sys.exit(f"ERROR: {e}")

    sender = Sender(args.server)
    sender.start()
    glow = Glow(args.server, args.glow_floor, args.glow_top)
    glow.start()
    log = dt.EventLog(out / dt.EVENTS, DISCS)
    taps_f = open(out / "taps.csv", "w", newline="", encoding="utf-8")
    taps_w = csv.DictWriter(taps_f, fieldnames=TAP_COLS)
    taps_w.writeheader()

    n_ev = 0
    mode = args.mode if args.mode in MODES else 1
    sender.state = {"mode": mode, "mode_name": MODES[mode]}
    last_arc = None                               # (angle, width) of the arc on the ring
    lags = {0: [], 4: []}                         # Pico processing lag per event (ms): mode 4 vs others
    try:
        cfg = pico.configure(args.pre, args.post, args.thr)
        dcfg = pico.configure_double(args.gap, 50, args.env, 5, args.min_gap)
        cm.write_json(out / dt.SETTINGS, {**cfg, **dcfg, "discs": DISCS, "sharp_gate_mV": args.sharp_gate,
                                          "side_cm": args.side, "ack_timeout_s": args.ack_timeout,
                                          "led": not args.no_led, "firmware": pico.banner,
                                          "code": cm.code_version()})
        print(f"\nHearth bridge running - fast-rise trigger {cfg['thr_mv']:g} mV, tap 2 "
              f"{dcfg['min_gap_ms']:g}-{dcfg['gap_ms']:g} ms after tap 1, sharpness gate {args.sharp_gate:g} mV")
        print(f"Server: {sender.url}   Log: {out}")
        print(f"Double tap = sent to server -> LED on its reply (or after {args.ack_timeout * 1000:.0f} ms)"
              + ("  [LED disabled]" if args.no_led else ""))
        print("Single tap = sent only (for calibration) | double tap on a foot = next mode | Ctrl+C = stop")
        print(f"Mode {mode}: {MODES[mode]}\n")

        while True:
            pico.arm_double()
            glow.active = mode == 4 and last_arc is not None and not args.no_led
            d = pico.wait_double(cancel=(lambda: glow.pump(pico)) if glow.active else None,
                                 poll=GLOW_PUMP_S if glow.active else 0.05)
            t_rx = time.time()
            p_rx = time.perf_counter()
            n_ev += 1
            path = out / "data" / f"evt_{n_ev:04d}.npz"
            dt.save_event(path, d, n_ev)
            e = dt.load_event(path)
            row = dt.event_metrics(e, DISCS)
            row.update(block=0, tags="phone_link")

            bad = d.tap1.fifo_overflow or d.tap1.ring_overrun
            sharp = sharp_peak_mv(e) if args.sharp_gate > 0 and not bad else float("nan")
            rejected = sharp == sharp and sharp < args.sharp_gate
            if bad:
                row["flag"], row["note"] = "bad", "capture error (FIFO/ring overrun)"
            elif rejected:
                row["flag"] = "bad"
                row["note"] = f"rejected live: no sharp onset ({sharp:.0f} mV < gate {args.sharp_gate:g})"
            log.add(row)
            lag_ms = cm.fnum(row.get("max_lag_ms"))
            if lag_ms == lag_ms:
                lags[4 if mode == 4 else 0].append(round(lag_ms, 1))
            if bad or rejected:
                print(f"   evt_{n_ev:04d}  ignored - {row['note']}")
                time.sleep(args.rearm)
                continue

            # A double tap on one of Hearth's feet is a gesture, not a speaker cue: step the mode.
            foot, foot_score = foot_gesture(row, d.is_double)
            if foot:
                mode = mode % len(MODES) + 1
                sender.state = {"mode": mode, "mode_name": MODES[mode]}
                reply = sender.send({"kind": "gesture", "gesture": "foot", "foot": foot,
                                     "score": clean(foot_score, 2), "mode": mode, "mode_name": MODES[mode],
                                     "event_id": n_ev, "t": round(t_rx, 3)})
                led_ms = float("nan")
                if not args.no_led:
                    t0 = time.perf_counter()
                    pico.led("DOTS", mode, args.bright)          # n dots = mode n
                    time.sleep(MODE_SHOW_S)
                    pie = pie_hex(reply.data.get("balance"), args.bright) \
                        if mode == 3 and reply.done.wait(args.ack_timeout) and reply.ok else None
                    if pie:
                        pico.led("SLOTS", pie)
                    elif mode == 4 and last_arc is not None:
                        pico.led("GLOW", last_arc[0], GLOW_BASE_B, GLOW_BASE_W)
                        glow.restart()
                    elif last_arc is not None:                     # back to the speaker, in the new mode's width
                        pico.led("ARC", last_arc[0], args.bright, arc_width(mode, last_arc[1]))
                    else:
                        pico.led("OFF")
                    led_ms = (time.perf_counter() - t0) * 1000
                taps_w.writerow({"event_id": n_ev, "t_rx": f"{t_rx:.3f}", "kind": "foot", "gap_ms": fmt(d.gap_ms, 0),
                                 "sharp_mV": fmt(sharp, 0), "led_trigger": "mode change", "led_ms": fmt(led_ms, 0),
                                 "mode": mode, "foot": foot, "foot_score": fmt(foot_score, 2)})
                taps_f.flush()
                print(f"   evt_{n_ev:04d}  FOOT {foot}  (score {foot_score:.2f}) -> mode {mode}: {MODES[mode]}")
                time.sleep(args.rearm)
                continue

            per_tap = []
            for k in (1, 2):
                est = float("nan")
                if row.get(f"t{k}_quality") == "ok":
                    est, _ = ang.tap_estimate([cm.fnum(row.get(f"t{k}_onset_us_{c}")) for c in CHANNELS],
                                              args.side)
                per_tap.append(est)
            good = [a for a in per_tap if a == a]
            if not good:
                print(f"   evt_{n_ev:04d}  ignored - no usable onsets")
                time.sleep(args.rearm)
                continue

            angle = circ_mean(good)
            disagree = abs(ang.ang_err(per_tap[0], per_tap[1])) if len(good) == 2 else float("nan")
            kind = "double" if d.is_double else "single"
            process_ms = (time.perf_counter() - p_rx) * 1000

            # 1. tell the server (it switches the mic before replying)
            p_sent = time.perf_counter()
            width = arc_width(mode, disagree)
            reply = sender.send({"kind": kind, "event_id": n_ev, "t": round(t_rx, 3), "angle": clean(angle),
                                 "tap1": clean(per_tap[0]), "tap2": clean(per_tap[1]),
                                 "disagree": clean(disagree), "gap_ms": clean(d.gap_ms),
                                 "sharp_mV": clean(sharp, 0), "process_ms": clean(process_ms),
                                 "mode": mode, "mode_name": MODES[mode], "led_width": width,
                                 "foot_score": clean(foot_score, 2)})
            trigger, ack_ms, selected, led_ms = "", float("nan"), "", float("nan")
            if kind == "double":
                # 2. wait for the reply, but never longer than the timeout
                answered = reply.done.wait(args.ack_timeout)
                got = answered and reply.ok
                ack_ms = (time.perf_counter() - p_sent) * 1000
                trigger = "server reply" if got else ("server error" if answered else "timeout")
                selected = str(reply.data.get("selected") or "") if got else ""
                # 3. LED cue (not for calibration taps - they must not look like a speaker cue)
                if got and reply.data.get("led") is False:
                    trigger = "calibration tap, no LED"
                elif args.no_led:
                    trigger += " (LED off)"
                else:
                    t0 = time.perf_counter()
                    pie = pie_hex(reply.data.get("balance"), args.bright) if mode == 3 and got else None
                    if pie:
                        pico.led("SLOTS", pie)                     # Balance: pie, new speaker's slice brightest
                        trigger += " (balance pie)"
                    elif mode == 4:                                # Voice: glide, then the Pico's glow takes over
                        pico.led("GLIDE", int(round(angle)) % 360, args.glide, GLOW_BASE_B, GLOW_BASE_W)
                        pico.led("GLOW", int(round(angle)) % 360, GLOW_BASE_B, GLOW_BASE_W)
                        glow.restart()
                    else:
                        pico.led("GLIDE", int(round(angle)) % 360, args.glide, args.bright, width)
                    led_ms = (time.perf_counter() - t0) * 1000
                    last_arc = (int(round(angle)) % 360, disagree)

            taps_w.writerow({"event_id": n_ev, "t_rx": f"{t_rx:.3f}", "kind": kind,
                             "angle_deg": fmt(angle), "tap1_deg": fmt(per_tap[0]), "tap2_deg": fmt(per_tap[1]),
                             "disagree_deg": fmt(disagree), "gap_ms": fmt(d.gap_ms, 0), "sharp_mV": fmt(sharp, 0),
                             "process_ms": fmt(process_ms, 0), "led_trigger": trigger, "ack_ms": fmt(ack_ms),
                             "selected": selected, "led_ms": fmt(led_ms, 0),
                             "mode": mode, "led_width": width if kind == "double" else "",
                             "foot_score": fmt(foot_score, 2)})
            taps_f.flush()
            if kind == "double":
                print(f"   evt_{n_ev:04d}  DOUBLE  {angle:5.1f} deg   (gap {d.gap_ms:3.0f} ms, taps disagree "
                      f"{disagree:4.1f} deg, processing {process_ms:.0f} ms) -> {trigger} "
                      f"({ack_ms:.0f} ms)" + (f", mic: {selected}" if selected else "")
                      + (f", arc {width}" if mode == 2 else ""))
            else:
                print(f"   evt_{n_ev:04d}  SINGLE  {angle:5.1f} deg   (tap 1 only, processing {process_ms:.0f} ms)")
            time.sleep(args.rearm)
    except KeyboardInterrupt:
        print("\nStopped.")
    except PicoError as e:
        print(f"\nERROR: {e}")
    finally:
        if not args.no_led:
            try:
                pico.led("OFF")
            except Exception:
                pass
        if glow.beats_sent or glow.steps_sent:
            lag = lambda v: f"median {sorted(v)[len(v) // 2]:.0f} ms, max {max(v):.0f} ms" if v else "no taps"
            print(f"Voice glow: {glow.beats_sent} beats and {glow.steps_sent} brightness changes sent | Pico lag on "
                  f"double taps - mode 4: {lag(lags[4])}; other modes: {lag(lags[0])}")
            cm.write_json(out / "glow.json", {"beats_sent": glow.beats_sent, "brightness_changes": glow.steps_sent,
                                              "pico_lag_ms_mode4": lags[4], "pico_lag_ms_other": lags[0]})
        pico.close()
        taps_f.close()
        print(f"{n_ev} events saved in {out}")


def main():
    ap = argparse.ArgumentParser(description="Puck -> phone-link server bridge.", usage=__doc__)
    # 127.0.0.1, not localhost: on Windows "localhost" tries IPv6 first, and a refused
    # IPv6 connection can cost ~2 s before it falls back to IPv4
    ap.add_argument("--server", default="http://127.0.0.1:8000", help="phone-link server address")
    ap.add_argument("--ack-timeout", type=float, default=1.5,
                    help="longest wait for the server's reply before the LED moves anyway, s "
                         "(1.5 since 13 Dec: motion selection waits up to 1 s for the phones' samples)")
    ap.add_argument("--no-led", action="store_true", help="don't drive the LED (e.g. ring not wired)")
    ap.add_argument("--thr", type=float, default=30.0, help="fast-rise trigger, mV (T099: 30)")
    ap.add_argument("--pre", type=float, default=10.0, help="pre-trigger, ms (T099: 10)")
    ap.add_argument("--post", type=float, default=15.0, help="post-trigger, ms (T099: 15)")
    ap.add_argument("--gap", type=float, default=400.0, help="max gap tap 1 -> tap 2, ms (T099: 400)")
    ap.add_argument("--min-gap", type=float, default=180.0, help="min gap tap 1 -> tap 2, ms (T099: 180)")
    ap.add_argument("--env", type=float, default=450.0, help="envelope length, ms (T099: 450)")
    ap.add_argument("--sharp-gate", type=float, default=50.0, help="pen-tap sharpness gate, mV (T099: 50; 0 = off)")
    ap.add_argument("--side", type=float, default=10.0, help="disc triangle side, cm (C19: 10; speed check only)")
    ap.add_argument("--bright", type=float, default=60.0, help="LED brightness 0-255 (cap 80)")
    ap.add_argument("--glide", type=float, default=400.0, help="LED glide time, ms")
    ap.add_argument("--rearm", type=float, default=0.5, help="pause before re-arming, s (lets the ringing die)")
    ap.add_argument("--no-upload", action="store_true", help="skip the firmware upload")
    ap.add_argument("--mode", type=int, default=1,
                    help="LED mode at start: 1 quiet, 2 confidence, 3 balance, 4 voice (foot double tap = next)")
    ap.add_argument("--glow-floor", type=float, default=-48.0, help="voice glow: mic level shown as silence, dBFS")
    ap.add_argument("--glow-top", type=float, default=-22.0, help="voice glow: mic level shown at full glow, dBFS")
    run(ap.parse_args())


if __name__ == "__main__":
    main()

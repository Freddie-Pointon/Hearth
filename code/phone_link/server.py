"""
server.py - HERD phone link server (DESE71003), steps 2-8: join, dashboard, taps, calibration,
             selection, audio, phone motion sensors, motion-based selection

Laptop side of the phone link. Serves:
  /dashboard        laptop-only page: QR code to join, live list of phones
  /join?t=TOKEN     phone page: enter a name, stay connected
  /qr.svg           QR code of the current join link (laptop only)
  /api/state        current state as JSON (laptop only)
  /api/tap          POST: taps (and heartbeats) from puck_bridge.py (laptop only)
  /ws/phone         phone WebSocket (needs the session token)
  /ws/audio         phone microphone stream (token + phone id), binary 20 ms frames
  /ws/dash          dashboard WebSocket (laptop only)

Run:
  pip install aiohttp qrcode
  python server.py            local mode: phones join at http://<laptop-ip>:8000
                              (each phone needs the Chrome flag for that address)
  python server.py --tunnel   starts cloudflared and puts its https address in the QR
  options: --select motion|calibration  --win-ratio 2  --lead-ratio 1.5  --tap-win 0.1
Then open http://localhost:8000/dashboard on the laptop.

Design notes
  - A new random session token is made every run and put in the QR link, so only
    people who can see the QR can join (the tunnel address itself is public).
  - Each phone keeps a random device id in its browser storage, so a page refresh
    or network drop rejoins as the same phone (needed later to keep calibration).
  - The server pings every phone every 2 s. The reply gives liveness, round-trip
    time and an estimate of the phone-laptop clock offset (for later fusion of
    phone sensor data with puck tap times).
  - Through the tunnel every request arrives from 127.0.0.1, so "laptop only" is
    decided by the absence of Cloudflare's headers, not just the address.
  - Every event is appended to logs/events_<start time>.jsonl.
  - Taps come from puck_bridge.py (source "puck") or from clicking the dashboard's
    table view (source "sim"), so later steps can be built and tested without the rig.
  - Calibration (step 4): a phone asks to calibrate, then the next CAL_TAPS taps (any
    kind, any source) within CAL_WINDOW s belong to it. Only one phone calibrates at a
    time, so a stray tap can't be given to the wrong phone. The phone's angle is the
    circular mean; if any tap is more than CAL_MAX_DEV from it, the user redoes it.
    Angles are in the puck's own measured frame, so a fixed direction bias (T099:
    +14 to +43 deg at 240-300 deg) is the same for calibration and later taps and
    cancels. Calibrations are saved in calibration.json by phone id and reloaded.
  - Selection (step 5): every double tap that is not a calibration tap selects the
    calibrated, online, responding phone whose angle is closest to the tap, if it is
    within ZONE_DEG; otherwise nobody (the LED still moves). The selection holds until
    the next double tap (talking stick). It is decided before /api/tap replies, and
    the bridge only moves the LED (the cue to speak) after that reply.
  - Audio (step 6): every joined phone streams its mic all the time on its own socket
    (so audio never delays control messages): 20 ms frames of 16 kHz int16 mono, each
    with the phone's send time and a sequence number. The server keeps a short buffer
    per phone. A 20 ms clock (the "router") takes one frame from the selected phone's
    buffer and writes it to listener.wav - exactly what a hearing aid would be sent.
    Buffers of unselected phones are kept short, so after a switch the first audio
    played is fresh. JB_TARGET frames are kept ready to absorb network jitter; beyond
    JB_MAX the oldest are dropped so the delay cannot creep up. Each phone's own
    stream is also saved (lost frames filled with silence), and every switch is
    logged with its time in listener.wav. One-way delay = arrival time minus the
    phone's send time corrected by the measured clock offset.
  - Motion selection (13 Dec 2026, default; --select calibration for the old way): no set-up.
    Every double tap scores each phone: largest |z acceleration - running median| or rotation rate
    within +-TAP_WIN of the two predicted tap times (tap 1 = capture arrival - 551 ms, T100), divided
    by that phone's own quiet level (95th percentile of the same statistic over the last 30 s,
    taps and pick-ups left out). A clear winner (>= WIN_RATIO x quiet and >= LEAD_RATIO x the
    runner-up; >= LONE_RATIO if no other phone can vote) becomes the mic and its puck angle is remembered (last DIR_KEEP wins = its learned
    direction). Unclear -> the phone whose learned direction is nearest the tap within ZONE_DEG;
    else the current phone keeps the mic. The first phone to join starts live. Phones being picked
    up or slid (sustained motion) don't vote, and lose their learned direction. The reply to the
    bridge waits for the phones' samples (at most MOTION_WAIT), so the LED still moves after the
    switch.
  - Haptic audio (13 Dec 2026, default; --audio raw for the old way): to avoid sending speech, each
    phone runs the Ohm stone's filter itself (static/haptic_dsp.js: stone firmware biquads 80-308 Hz,
    the DualSense rig's noise gate, 8th-order 400 Hz anti-alias) and sends only 1 kHz samples, plus
    its frame level, speech level and speech beats (for Hearth's glow). Nothing above 500 Hz
    leaves the phone; 58 bytes per 20 ms instead of 652. The router plays the selected phone's
    signal into listener.wav (1 kHz) and, through haptic_out.py, on the DualSense actuators
    (stone gain x9.6 + --haptic-boost, hard clip). Recordings are of what was sent (1 kHz).
  - Motion sensors (step 7, feasibility): each phone sends its accelerometer and
    gyroscope samples (Chrome devicemotion, ~60 Hz) in batches. They are saved raw to
    <name>_imu.csv (phone time and laptop time) and, for every real puck tap, the
    server measures how strongly each phone felt it: the peak high-passed
    acceleration in a window around the tap, against that phone's own background
    level just before. Question being tested: does the phone next to a double tap
    feel it clearly more than phones further away? If so, taps alone could pair
    phones (no calibration button) and keep their positions up to date.
"""
import argparse
import asyncio
import json
import math
import re
import secrets
import shutil
import socket
import struct
import time
import wave
from array import array
from collections import deque
from pathlib import Path

import qrcode
import qrcode.image.svg
from aiohttp import WSMsgType, web

from beats import BeatDetector                     # speech beats for Hearth's voice glow
from haptic_out import HapticOut                   # PS5 DualSense output (haptic mode)

HERE = Path(__file__).parent
STATIC = HERE / "static"
LOG_DIR = HERE / "logs"
PORT = 8000
PING_EVERY = 2.0          # s between pings to each phone
STALE_AFTER = 6.0         # s without a reply -> shown as "no response"
SYNC_SAMPLES = 15         # pings kept for the clock-offset estimate
PUCK_TIMEOUT = 12.0       # s without a heartbeat or tap -> puck shown as offline
TAP_HISTORY = 50          # taps kept in memory (all of them go to the event log)
CAL_TAPS = 3              # taps per calibration
CAL_WINDOW = 20.0         # s to finish a calibration
CAL_MAX_DEV = 20.0        # deg: any calibration tap further than this from the mean -> redo
ZONE_DEG = 60.0           # half-width of a phone's selection zone (used from step 5)
CAL_FILE = HERE / "calibration.json"
REC_DIR = HERE / "recordings"
AUDIO_RATE = 16000
FRAME_SAMPLES = 320                       # 20 ms
FRAME_S = FRAME_SAMPLES / AUDIO_RATE
FRAME_BYTES = FRAME_SAMPLES * 2
HDR = struct.Struct("<dI")                # phone send time (ms since 1970, float64), sequence no.
LIVE_FRAMES = 5                           # frames (100 ms) in the live level used by Hearth's voice glow
JB_TARGET = 4                             # frames (80 ms) kept ready before playing
JB_MAX = 15                               # frames (300 ms): beyond this the oldest are dropped
SILENCE = bytes(FRAME_BYTES)
HAPTIC_RATE = 1000                        # haptic mode: what the phone sends (static/haptic_dsp.js)
HAPTIC_SAMPLES = 20                       # 20 ms
HAPTIC_EXTRA = struct.Struct("<hhBB")     # frame level dB x10, speech level dB x10, beats, flags
HAPTIC_BYTES = HAPTIC_SAMPLES * 2
GATE_DB = 12.0                            # phone noise gate: opens this far above the background
STONE_GAIN = 4 * 2.4                      # stone: mic pre-gain x4 * output gain x2.4 (13 Dec recordings:
                                          # phone speech peaks 0.97-1.01 of full scale at this gain)


def fmt_spec(fmt):
    """(sample rate, payload bytes after the header, silence frame) for an audio format."""
    if fmt == "haptic":
        return HAPTIC_RATE, HAPTIC_EXTRA.size + HAPTIC_BYTES, bytes(HAPTIC_BYTES)
    return AUDIO_RATE, FRAME_BYTES, SILENCE
IMU_HP_ALPHA = 0.1                        # EMA for the high-pass (~1 Hz at 60 Hz)
FELT_BEFORE, FELT_AFTER = 1.2, 0.2        # s around the capture's arrival: both taps of a
                                          # double tap happen ~0.45-0.9 s before it arrives
FELT_BASE = 3.0                           # s of background before that window
FELT_DELAY = 1.2                          # s to wait for the phones' samples to arrive
IMU_STALE = 1.5           # s since a phone's last motion sample before the server stops waiting for it
IMU_KEEP_S = 40.0                         # s of motion samples kept per phone (quiet level + taps)

# Motion selection (13 Dec 2026): the phone that felt the double tap most strongly, relative to
# its own quiet level, becomes the mic (T100: 9/10 closest-phone picks). Defaults; most can be
# changed on the command line.
TAP_LEAD = 0.551          # s: tap 1 happened this long before the capture reached the laptop (T100)
TAP_WIN = 0.10            # s: half-width of the window searched around each predicted tap time
                          #    (T100 used 0.035 offline; the live clock offset is only good to tens of ms)
MOTION_WAIT = 1.0         # s: longest wait for the phones' samples to cover tap 2
WIN_RATIO = 2.0           # winner must feel the tap >= this x its own quiet level ...
LEAD_RATIO = 1.5          # ... and >= this x the runner-up
LONE_RATIO = 4.0          # a phone voting alone (others warming up / moving / absent) needs >= this x
QUIET_SPAN = 30.0         # s of recent samples used for the quiet level
QUIET_PCT = 0.95          # percentile of the windowed peaks taken as the quiet level (0.99 on 13 Dec
                          # 13:25 let a few unreported knocks set it: Freddie 0.1 -> 0.7 m/s^2, taps missed)
QUIET_MIN_S = 5.0         # s of quiet data needed before a phone can vote ("warming up")
QUIET_TAP_EXCL = (1.3, 0.2)   # s before / after each capture arrival left out of the quiet level (T100)
ACC_MED_N = 30            # samples in the running median removed from z acceleration (T100, ~0.5 s)
ACC_FLOOR, GYRO_FLOOR = 0.05, 0.1         # smallest quiet levels used (Chrome steps: 0.1 m/s^2, 0.1 deg/s)
MOVE_GYRO = 20.0          # deg/s ...
MOVE_ACC = 1.0            # ... or m/s^2 (high-passed): a sample counts as "handled"
MOVE_N = 15               # handled samples within the last second -> picked up / slid (~0.25 s at 60 Hz)
MOVE_SETTLE = 0.5         # s after the last handled sample before the phone can vote again
MOVE_MARGIN = 0.2         # s before tap 1 that must be free of handling (with MOVE_SETTLE: ~0.7 s
                          # still before the tap; was 2 s + 1 s until 13 Dec 14:30 - a phone put back
                          # down needed a second double tap, see session 14:06 taps 32/36/44/52/64)
QUIET_MOVE_EXCL = 2.0     # s after a pick-up left out of the quiet level (put-down vibration)
DIR_KEEP = 5              # confident wins remembered per phone for its learned direction

IMU_COLS = ["t_phone_ms", "t_laptop_ms", "ax", "ay", "az", "lin_x", "lin_y", "lin_z",
            "rot_alpha", "rot_beta", "rot_gamma", "hp_mag"]
# Phone colours (13 Dec 2026): HERD magenta first, then hues the LED ring can show distinctly, so a
# phone's slice of the Balance pie on Hearth matches its dot on the dashboard and its own page.
# Screen colour -> LED colour (R, G, B at full scale; the bridge scales by brightness).
COLOURS = ["#EC078D", "#22C7E8", "#F5A623", "#3DD068", "#9D7BFF", "#F2F2F0"]
LED_RGB = {"#EC078D": (255, 0, 110), "#22C7E8": (0, 170, 255), "#F5A623": (255, 110, 0),
           "#3DD068": (0, 255, 50), "#9D7BFF": (110, 0, 255), "#F2F2F0": (180, 180, 180)}
TUNNEL_RE = re.compile(r"https://[a-z0-9-]+\.trycloudflare\.com")
CLOUDFLARED_FALLBACK = Path(r"C:\Program Files (x86)\cloudflared\cloudflared.exe")


# ---------------------------------------------------------------- helpers ----

def lan_ip():
    """IP of the network interface that faces outwards (no packets are sent)."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


def is_local(request):
    """True only for requests made on this laptop, not through the tunnel."""
    if "Cf-Connecting-Ip" in request.headers or "Cf-Ray" in request.headers:
        return False
    return request.remote in ("127.0.0.1", "::1")


def clean_name(name):
    name = " ".join(str(name or "").split())[:24]
    return name or "Guest"


def short_ua(ua):
    ua = str(ua or "")
    os_m = re.search(r"Android (\d+)", ua)
    br_m = re.search(r"Chrome/(\d+)", ua)
    os_s = f"Android {os_m.group(1)}" if os_m else ("Windows" if "Windows" in ua else "other")
    return f"{os_s} / Chrome {br_m.group(1)}" if br_m else os_s


def join_url(app):
    base = app["rt"]["public_base"]
    return f"{base}/join?t={app['token']}" if base else None


def log_event(app, event, **fields):
    rec = {"t": round(time.time(), 3), "event": event, **fields}
    print(f"[{time.strftime('%H:%M:%S')}] {event} "
          + " ".join(f"{k}={v}" for k, v in fields.items()))
    with open(app["log_path"], "a", encoding="utf-8") as f:
        f.write(json.dumps(rec) + "\n")


# ------------------------------------------------------------------ state ----

class Phone:
    def __init__(self, pid, name, colour):
        self.id = pid
        self.name = name
        self.colour = colour
        self.ws = None
        self.online = False
        self.visible = True
        self.ua = ""
        self.connected_at = None          # wall time of current connection
        self.last_pong = 0.0              # monotonic
        self.rtt_ms = None
        self.offset_ms = None             # phone clock minus laptop clock
        self.sync = deque(maxlen=SYNC_SAMPLES)   # (rtt_s, offset_s)
        self.angle = None                 # calibrated direction, deg (puck frame)
        self.cal_spread = None            # largest calibration tap deviation, deg
        self.cal_time = None              # wall time of the calibration
        self.audio = None                 # AudioIn once the phone has streamed
        self.imu = None                   # ImuIn once the phone has sent motion data
        self.dir_hist = deque(maxlen=DIR_KEEP)   # puck angles of its last confident motion wins
        self.learned = None               # circular mean of dir_hist, deg (motion mode)

    def learn(self, angle):
        self.dir_hist.append(angle)
        self.learned = round(circ_mean(self.dir_hist), 1)

    def forget_direction(self):
        self.dir_hist.clear()
        self.learned = None

    def motion_state(self):
        if self.imu is None:
            return "no data"
        if self.imu.moving_now():
            return "moving"
        return "ready" if self.imu.ready() else "warming up"

    def public(self, now):
        return {
            "id": self.id,
            "name": self.name,
            "colour": self.colour,
            "online": self.online,
            "visible": self.visible,
            "stale": self.online and (now - self.last_pong) > STALE_AFTER,
            "rtt_ms": None if self.rtt_ms is None else round(self.rtt_ms, 1),
            "offset_ms": None if self.offset_ms is None else round(self.offset_ms, 1),
            "connected_s": round(time.time() - self.connected_at)
                           if self.online and self.connected_at else None,
            "ua": self.ua,
            "angle": self.angle,
            "cal_spread": self.cal_spread,
            "cal_time": self.cal_time,
            "learned": self.learned,
            "learned_n": len(self.dir_hist),
            "motion": self.motion_state() if self.online else None,
        }

    async def tell(self, obj):
        if self.ws is not None and not self.ws.closed:
            try:
                await self.ws.send_json(obj)
            except Exception:
                pass


class AudioIn:
    """One phone's microphone stream: jitter buffer, own recording, statistics."""

    def __init__(self, phone, folder, fmt="raw"):
        safe = re.sub(r"[^A-Za-z0-9]+", "_", phone.name).strip("_") or "phone"
        self.fmt = fmt
        self.rate, self.payload, self.silence = fmt_spec(fmt)
        self.path = folder / f"{safe}_{phone.id[:6]}{'_haptic' if fmt == 'haptic' else ''}.wav"
        self.q = deque()
        self.ws = None
        self.wav = None
        self.last_seq = None
        self.last_rx = 0.0
        self.received = self.lost = self.dropped = self.underruns = 0
        self.lat = deque(maxlen=150)      # one-way delay, ms
        self.sq, self.n = 0.0, 0          # level since the last report
        self.level_db = None
        self.fast = deque(maxlen=LIVE_FRAMES)       # mean square of the newest frames
        self.beat = BeatDetector()                  # speech beats (syllable / word onsets)
        self.beats_n = 0
        self.speech_db = -120.0                     # smoothed speech-band level (beat detector)
        self.gate_open = 0                          # haptic: frames with the phone's gate open
        self.bytes = 0                              # bytes received (header included)
        self.bad = 0                                # frames of the wrong size (e.g. an old page)
        self.info = {}

    def add(self, seq, pt_ms, payload, offset_ms):
        if self.last_seq is not None:
            gap = seq - self.last_seq - 1
            if gap < 0:
                return                    # old or repeated frame
            if gap:
                self.lost += gap
                if self.wav and gap <= 50:            # keep the recording's timing
                    self.wav.writeframes(self.silence * gap)
        self.last_seq = seq
        self.received += 1
        self.last_rx = time.monotonic()
        if offset_ms is not None:
            self.lat.append(time.time() * 1000 - (pt_ms - offset_ms))
        self.bytes += HDR.size + len(payload)
        if self.fmt == "haptic":                     # levels and beats were worked out on the phone
            lvl, sp, nb, flags = HAPTIC_EXTRA.unpack_from(payload)
            pcm = payload[HAPTIC_EXTRA.size:]
            ms = 10 ** (lvl / 100) * 32768 ** 2      # frame mean square, int16 units
            self.sq += ms * FRAME_SAMPLES
            self.n += FRAME_SAMPLES
            self.fast.append(ms)
            self.beats_n += nb
            self.speech_db = sp / 10
            self.gate_open += flags & 1
        else:
            pcm = payload
            a = array("h")
            a.frombytes(pcm)
            fsq = sum(x * x for x in a)
            self.sq += fsq
            self.n += len(a)
            self.fast.append(fsq / max(1, len(a)))   # live level: last LIVE_FRAMES frames (voice glow)
            self.beats_n += len(self.beat.feed(a))
            self.speech_db = self.beat.level
        self.q.append(pcm)
        if self.wav:
            self.wav.writeframes(pcm)

    def live_db(self):
        if not self.fast:
            return None
        ms = sum(self.fast) / len(self.fast)
        return round(10 * math.log10(ms / 32768 ** 2), 1) if ms > 0 else -120.0

    def report(self):
        if self.n:
            rms = math.sqrt(self.sq / self.n)
            self.level_db = round(20 * math.log10(rms / 32768), 1) if rms > 0 else -120.0
        self.sq, self.n = 0.0, 0
        lat = sorted(self.lat)
        total = self.received + self.lost
        return {
            "streaming": self.ws is not None and time.monotonic() - self.last_rx < 1.0,
            "level_db": self.level_db,
            "delay_ms": round(lat[len(lat) // 2]) if lat else None,
            "loss_pct": round(100 * self.lost / total, 2) if total else None,
            "buffer_ms": round(len(self.q) * FRAME_S * 1000),
            "underruns": self.underruns,
        }


class ImuIn:
    """One phone's motion sensor stream: raw CSV, a IMU_KEEP_S buffer for tap scoring and the
    quiet level, and detection of the phone being picked up or slid."""

    def __init__(self, phone, folder):
        safe = re.sub(r"[^A-Za-z0-9]+", "_", phone.name).strip("_") or "phone"
        self.path = folder / f"{safe}_{phone.id[:6]}_imu.csv"
        self.f = open(self.path, "w", encoding="utf-8")
        self.f.write(",".join(IMU_COLS) + "\n")
        self.buf = deque()                # (t_laptop_s, hp_mag, gyro_mag, az)
        self.ema = None                   # per-axis running mean (the part removed)
        self.times = deque(maxlen=120)    # phone sample times, for the rate
        self.count = 0
        self.latest_t = 0.0               # laptop time of the newest sample, s
        self.busy = deque()               # laptop times of "handled" samples in the last second
        self.moves = deque(maxlen=50)     # [start, end] laptop times of pick-ups / slides
        self.first_t = None               # laptop time of the first sample

    def add(self, samples, offset_ms):
        """Store a batch. Returns True if a new pick-up / slide started in it."""
        lines, new_move = [], False
        for smp in samples:
            if not isinstance(smp, list) or len(smp) < 10:
                continue
            t_ph, ax, ay, az, lx, ly, lz, ra, rb, rg = smp[:10]
            if t_ph is None:
                continue
            hp = None
            if None not in (ax, ay, az):
                v = (float(ax), float(ay), float(az))
                if self.ema is None:
                    self.ema = list(v)
                d = [v[i] - self.ema[i] for i in range(3)]
                self.ema = [self.ema[i] + IMU_HP_ALPHA * d[i] for i in range(3)]
                hp = math.sqrt(sum(x * x for x in d))
            gyro = math.sqrt(sum(float(x) ** 2 for x in (ra, rb, rg) if x is not None))
            t_lap = t_ph - offset_ms if offset_ms is not None else None
            if t_lap is not None and hp is not None:
                t = t_lap / 1000
                self.buf.append((t, hp, gyro, float(az)))
                self.latest_t = max(self.latest_t, t)
                if self.first_t is None:
                    self.first_t = t
                new_move |= self._track_move(t, hp, gyro)
            self.times.append(t_ph)
            self.count += 1
            row = [t_ph, t_lap, ax, ay, az, lx, ly, lz, ra, rb, rg, hp]
            lines.append(",".join("" if x is None else (f"{x:.4f}" if isinstance(x, float) else str(x))
                                  for x in row))
        if lines:
            self.f.write("\n".join(lines) + "\n")
            self.f.flush()
        cutoff = time.time() - IMU_KEEP_S
        while self.buf and self.buf[0][0] < cutoff:
            self.buf.popleft()
        return new_move

    def _track_move(self, t, hp, gyro):
        if hp > MOVE_ACC or gyro > MOVE_GYRO:
            self.busy.append(t)
        while self.busy and self.busy[0] < t - 1.0:
            self.busy.popleft()
        if len(self.busy) >= MOVE_N:
            last = self.busy[-1]                      # the move ends at its last handled sample,
            if self.moves and last - self.moves[-1][1] < MOVE_SETTLE + 1.0:   # not when the count drops
                self.moves[-1][1] = last              # same move continues
                return False
            self.moves.append([self.busy[0], last])
            return True
        return False

    def moving_between(self, a, b):
        """True if a pick-up / slide (plus its settling time) overlaps a..b."""
        return any(s <= b and e + MOVE_SETTLE >= a for s, e in self.moves)

    def moving_now(self):
        return self.moving_between(time.time() - 0.5, time.time())

    def ready(self):
        return self.first_t is not None and self.latest_t - self.first_t >= QUIET_MIN_S

    def rate(self):
        if len(self.times) < 10:
            return None
        span = (self.times[-1] - self.times[0]) / 1000
        return round((len(self.times) - 1) / span, 1) if span > 0 else None

    # ---- motion selection ----
    def _series(self, t0, t1):
        """Samples in t0..t1 as (t, acc, gyro): acc = |z - running median of z| as in T100."""
        b = [x for x in self.buf if t0 - 0.6 <= x[0] <= t1 + 0.6]
        h = ACC_MED_N // 2
        out = []
        for i, x in enumerate(b):
            if t0 <= x[0] <= t1:
                w = sorted(y[3] for y in b[max(0, i - h): i + h])
                out.append((x[0], abs(x[3] - w[len(w) // 2]), x[2]))
        return out

    def response(self, t1, t2, win):
        """Peak acc / gyro in +-win around both predicted tap times, and the lag of the acc peak."""
        res = {"acc": None, "gyro": None, "lag_ms": None}
        for tc in (t1, t2):
            s = [x for x in self._series(tc - win, tc + win)]
            if not s:
                continue
            a = max(s, key=lambda x: x[1])
            g = max(x[2] for x in s)
            if res["acc"] is None or a[1] > res["acc"]:
                res["acc"], res["lag_ms"] = a[1], round((a[0] - tc) * 1000)
            res["gyro"] = g if res["gyro"] is None else max(res["gyro"], g)
        return res

    def quiet(self, tap_times, win):
        """99th percentile of the same windowed peak over the last QUIET_SPAN s, leaving out
        the time around taps and pick-ups. None while there is too little quiet data."""
        if not self.ready():
            return None
        now = self.latest_t
        s = self._series(now - QUIET_SPAN, now)
        if len(s) < 30:
            return None
        bad = [(t - QUIET_TAP_EXCL[0], t + QUIET_TAP_EXCL[1]) for t in tap_times]
        bad += [(a - 0.5, e + QUIET_MOVE_EXCL) for a, e in self.moves]
        keep = [not any(a <= x[0] <= b for a, b in bad) for x in s]
        rate = self.rate() or 60.0
        k = max(3, round(2 * win * rate))
        accs, gyrs = [], []
        for i in range(0, len(s) - k + 1):
            if all(keep[i:i + k]):
                seg = s[i:i + k]
                accs.append(max(x[1] for x in seg))
                gyrs.append(max(x[2] for x in seg))
        if len(accs) < QUIET_MIN_S * rate / 2:
            return None
        pct = lambda v: sorted(v)[min(len(v) - 1, int(QUIET_PCT * len(v)))]
        return {"acc": max(pct(accs), ACC_FLOOR), "gyro": max(pct(gyrs), GYRO_FLOOR), "n": len(accs)}

    def felt(self, t_tap):
        """Peak acceleration (m/s^2) and rotation (deg/s) around a tap, and background."""
        win = [b for b in self.buf if t_tap - FELT_BEFORE <= b[0] <= t_tap + FELT_AFTER]
        base = [b for b in self.buf if t_tap - FELT_BEFORE - FELT_BASE <= b[0] < t_tap - FELT_BEFORE]
        if not win:
            return None
        med = lambda xs: sorted(xs)[len(xs) // 2] if xs else None
        pk, pg = max(b[1] for b in win), max(b[2] for b in win)
        ba, bg = med([b[1] for b in base]), med([b[2] for b in base])
        return {"peak": round(pk, 3), "base": None if ba is None else round(ba, 3),
                "ratio": round(pk / max(ba, 0.005), 1) if ba is not None else None,
                "gyro_peak": round(pg, 2), "gyro_base": None if bg is None else round(bg, 2),
                "n": len(win)}


def open_wav(path, rate=AUDIO_RATE):
    w = wave.open(str(path), "wb")
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(rate)
    return w


def rec_folder(app):
    rt = app["rt"]
    if rt["rec_dir"] is None:
        rt["rec_dir"] = REC_DIR / f"session_{app['started']}"
        rt["rec_dir"].mkdir(parents=True, exist_ok=True)
        rt["listener"] = open_wav(rt["rec_dir"] / "listener.wav", fmt_spec(app["cfg"]["audio"])[0])
        log_event(app, "recording_start", folder=str(rt["rec_dir"]))
    return rt["rec_dir"]


def puck_online(app):
    return app["rt"]["puck_seen"] is not None and time.monotonic() - app["rt"]["puck_seen"] < PUCK_TIMEOUT


def state(app):
    now = time.monotonic()
    return {
        "type": "state",
        "mode": app["rt"]["mode"],
        "join_url": join_url(app),
        "puck_online": puck_online(app),
        "zone_deg": ZONE_DEG,
        "select_mode": app["cfg"]["select"],
        "audio_format": app["cfg"]["audio"],
        "hearth_mode": app["rt"]["hearth_mode"],
        "win_ratio": app["cfg"]["win_ratio"],
        "lead_ratio": app["cfg"]["lead_ratio"],
        "lone_ratio": app["cfg"]["lone_ratio"],
        "calibrating": cal_status(app),
        "selection": selection_status(app),
        "balance": balance(app),
        "phones": [p.public(now) for p in app["phones"].values()],
        "taps": list(app["taps"])[-10:],
    }


async def broadcast(app):
    msg = json.dumps(state(app))
    for ws in list(app["dashboards"]):
        try:
            await ws.send_str(msg)
        except Exception:
            app["dashboards"].discard(ws)


# ------------------------------------------------------------ calibration ----

def circ_mean(angles):
    sx = sum(math.sin(math.radians(a)) for a in angles)
    cx = sum(math.cos(math.radians(a)) for a in angles)
    return round(math.degrees(math.atan2(sx, cx)), 6) % 360.0


def ang_diff(a, b):
    """Signed a - b in -180..180 deg."""
    return (a - b + 180.0) % 360.0 - 180.0


def load_calibrations():
    try:
        return json.loads(CAL_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def save_calibrations(app):
    try:
        CAL_FILE.write_text(json.dumps(app["saved_cal"], indent=1), encoding="utf-8")
    except OSError as e:
        print(f"  !! could not save {CAL_FILE}: {e}")


def apply_saved_calibration(app, phone):
    c = app["saved_cal"].get(phone.id)
    if c:
        phone.angle, phone.cal_spread, phone.cal_time = c.get("angle"), c.get("spread"), c.get("t")


def cal_active(app):
    c = app["rt"]["cal"]
    return c if c and time.monotonic() - c["started"] < CAL_WINDOW else None


def cal_status(app):
    c = cal_active(app)
    if not c:
        return None
    p = app["phones"].get(c["phone_id"])
    return {"id": c["phone_id"], "name": p.name if p else "?", "n": len(c["samples"]),
            "need": CAL_TAPS, "remaining_s": round(CAL_WINDOW - (time.monotonic() - c["started"]))}


async def cal_start(app, phone):
    c = cal_active(app)
    if c and c["phone_id"] != phone.id:
        other = app["phones"].get(c["phone_id"])
        await phone.tell({"type": "cal_busy", "by": other.name if other else "another phone"})
        return
    app["rt"]["cal"] = {"phone_id": phone.id, "samples": [], "started": time.monotonic()}
    log_event(app, "cal_start", id=phone.id, name=phone.name)
    await phone.tell({"type": "cal_start", "need": CAL_TAPS, "window_s": CAL_WINDOW})
    await broadcast(app)


async def cal_stop(app, reason):
    """End the current calibration without a result (cancel, timeout, disconnect)."""
    c = app["rt"]["cal"]
    app["rt"]["cal"] = None
    if not c:
        return
    p = app["phones"].get(c["phone_id"])
    log_event(app, "cal_stop", id=c["phone_id"], name=p.name if p else "?", reason=reason)
    if p:
        await p.tell({"type": "cal_failed", "reason": reason})
    await broadcast(app)


async def cal_add_tap(app, tap):
    """Called for every tap while a calibration is running. Returns True if it was used."""
    c = cal_active(app)
    if not c:
        return False
    phone = app["phones"].get(c["phone_id"])
    if phone is None:
        app["rt"]["cal"] = None
        return False
    c["samples"].append(tap["angle"])
    n = len(c["samples"])
    await phone.tell({"type": "cal_progress", "n": n, "need": CAL_TAPS, "angle": tap["angle"]})
    if n < CAL_TAPS:
        return True

    # enough taps: score them
    app["rt"]["cal"] = None
    mean = circ_mean(c["samples"])
    devs = [abs(ang_diff(a, mean)) for a in c["samples"]]
    spread = round(max(devs), 1)
    if spread > CAL_MAX_DEV:
        log_event(app, "cal_failed", id=phone.id, name=phone.name, angles=c["samples"],
                  mean=round(mean, 1), spread=spread)
        await phone.tell({"type": "cal_failed", "angles": c["samples"],
                          "reason": f"one tap was {spread:.0f} deg from the average of the {CAL_TAPS} "
                                    f"(limit {CAL_MAX_DEV:.0f}) - tap the same spot next to your phone"})
    else:
        phone.angle, phone.cal_spread, phone.cal_time = round(mean, 1), spread, round(time.time())
        app["saved_cal"][phone.id] = {"angle": phone.angle, "spread": spread, "t": phone.cal_time,
                                      "name": phone.name, "taps": c["samples"]}
        save_calibrations(app)
        log_event(app, "cal_done", id=phone.id, name=phone.name, angle=phone.angle,
                  spread=spread, angles=c["samples"])
        await phone.tell({"type": "cal_done", "angle": phone.angle, "spread": spread})
    await broadcast(app)
    return True


async def cal_clear(app, phone):
    phone.angle = phone.cal_spread = phone.cal_time = None
    app["saved_cal"].pop(phone.id, None)
    save_calibrations(app)
    log_event(app, "cal_clear", id=phone.id, name=phone.name)
    await phone.tell({"type": "cal_cleared"})
    await broadcast(app)


# -------------------------------------------------------------- selection ----

def selection_status(app):
    sel = app["rt"]["selection"]
    if not sel:
        return None
    p = app["phones"].get(sel["id"]) if sel["id"] else None
    return {**sel, "name": p.name if p else None, "online": bool(p and p.online)}


def live_msg(app, phone):
    sel = app["rt"]["selection"]
    speaker = app["phones"].get(sel["id"]) if sel and sel["id"] else None
    return {"live": speaker is phone, "speaker": speaker.name if speaker else None}


async def select_calibration(app, tap):
    """Calibration mode: the calibrated phone closest in angle to the tap (within ZONE_DEG)."""
    now = time.monotonic()
    cands = [p for p in app["phones"].values()
             if p.angle is not None and p.online and now - p.last_pong <= STALE_AFTER]
    ranked = sorted(((abs(ang_diff(tap["angle"], p.angle)), p) for p in cands), key=lambda x: x[0])
    nearest_diff, nearest = ranked[0] if ranked else (None, None)
    chosen = nearest if nearest is not None and nearest_diff <= ZONE_DEG else None

    prev = app["rt"]["selection"]["id"] if app["rt"]["selection"] else None
    app["rt"]["selection"] = {
        "id": chosen.id if chosen else None,
        "tap_n": tap["n"],
        "tap_angle": tap["angle"],
        "diff": round(nearest_diff, 1) if chosen else None,
        "nearest": nearest.name if nearest else None,
        "nearest_diff": round(nearest_diff, 1) if nearest else None,
        "candidates": len(cands),
        "rule": "calibration" if chosen else "none",
        "t": round(time.time(), 3),
    }
    log_event(app, "select", tap=tap["n"], source=tap["source"], angle=tap["angle"],
              phone=chosen.name if chosen else None, phone_id=chosen.id if chosen else None,
              diff=app["rt"]["selection"]["diff"], nearest=app["rt"]["selection"]["nearest"],
              nearest_diff=app["rt"]["selection"]["nearest_diff"], candidates=len(cands),
              changed=(chosen.id if chosen else None) != prev)
    await tell_selection(app)
    return chosen


# --------------------------------------------------------------- balance ----
# Talk balance = how long each phone has been the selected mic (Hearth mode 3 shows it as a pie).

def bal_update(app):
    """Add the time since the last update to the phone that was selected (if it is online)."""
    b, now = app["rt"]["bal"], time.time()
    cur = app["phones"].get(b["cur"]) if b["cur"] else None
    if cur is not None and cur.online:
        b["secs"][cur.id] = b["secs"].get(cur.id, 0.0) + (now - b["cur_t"])
    sel = app["rt"]["selection"]
    b["cur"], b["cur_t"] = (sel["id"] if sel else None), now


def bal_reset(app):
    app["rt"]["bal"] = {"since": time.time(), "secs": {}, "cur": None, "cur_t": time.time()}
    bal_update(app)


PIE_SLOTS = 24      # Hearth's LEDs; slot i points at i * 15 deg (0 = disc A, anticlockwise)


def pie_layout(items):
    """Where each phone's slice goes on Hearth's ring: [{"id", "start", "n"}] in slots.
    Slices are in seating order (by each phone's direction), then the whole pie is turned (all 24
    positions tried) so each phone's direction falls inside its own slice where possible, then as
    near its centre as the slice sizes allow; phones with no known direction follow the others. Everyone with any time gets at least one LED (largest remainder)."""
    items = [x for x in items if x["share"] > 0][:PIE_SLOTS]
    if not items:
        return []
    order = sorted([x for x in items if x["dir"] is not None], key=lambda x: x["dir"] % 360) + \
        [x for x in items if x["dir"] is None]
    exact = [x["share"] * PIE_SLOTS for x in order]
    n = [max(1, int(e)) for e in exact]
    while sum(n) < PIE_SLOTS:
        i = max(range(len(n)), key=lambda j: exact[j] - n[j])
        n[i] += 1
    while sum(n) > PIE_SLOTS:
        i = max(range(len(n)), key=lambda j: n[j] - exact[j] if n[j] > 1 else -1)
        n[i] -= 1
    starts, s0 = [], 0
    for k in n:
        starts.append(s0)
        s0 += k
    step = 360 / PIE_SLOTS
    known = [(x["dir"], st, k) for x, st, k in zip(order, starts, n) if x["dir"] is not None]

    def cost(shift):
        # LED i points at i*15 deg, so a slice of slots st..st+k-1 covers (st-0.5)*15 .. (st+k-0.5)*15.
        # Main cost: how far each phone sits outside its own slice; tie-break: distance from the centre.
        c_out = c_mid = 0.0
        for d, st, k in known:
            mid = (st + shift + (k - 1) / 2) * step
            e = abs(ang_diff(d, mid))
            c_out += max(0.0, e - k * step / 2) ** 2
            c_mid += e * e
        return c_out + 0.01 * c_mid

    shift = min(range(PIE_SLOTS), key=cost) if known else 0
    return [{"id": x["id"], "start": (st + shift) % PIE_SLOTS, "n": k} for x, st, k in zip(order, starts, n)]


def balance(app):
    """Share of selected time per phone (join order), with screen and LED colours, and the pie layout
    Hearth and the dashboard both draw."""
    bal_update(app)
    b = app["rt"]["bal"]
    total = sum(b["secs"].values())
    sel = app["rt"]["selection"]["id"] if app["rt"]["selection"] else None
    motion = app["cfg"]["select"] == "motion"
    out = []
    for p in app["phones"].values():
        t = b["secs"].get(p.id, 0.0)
        if t > 0:
            out.append({"id": p.id, "name": p.name, "colour": p.colour, "led": LED_RGB.get(p.colour, (180, 180, 180)),
                        "secs": round(t, 1), "share": round(t / total, 4) if total else 0.0, "selected": p.id == sel,
                        "dir": p.learned if motion else p.angle})
    return {"since": round(b["since"]), "total_s": round(total, 1), "phones": out, "layout": pie_layout(out)}


async def tell_selection(app):
    bal_update(app)                               # close the previous speaker's time, start the new one
    for p in app["phones"].values():
        await p.tell({"type": "selection", **live_msg(app, p)})


def responding(app, p, now=None):
    now = time.monotonic() if now is None else now
    return p.online and now - p.last_pong <= STALE_AFTER


async def select_motion(app, tap):
    """Motion mode: score every phone on how strongly it felt this double tap (relative to its own
    quiet level); a clear winner becomes the mic and teaches the server its direction. If the
    motion evidence is unclear: nearest learned direction within ZONE_DEG, else keep the current
    phone. Returns the selected phone (or None)."""
    cfg, rt = app["cfg"], app["rt"]
    t_arrive = time.monotonic()
    phones = [p for p in app["phones"].values() if responding(app, p)]
    results, t1 = {}, None
    if tap.get("t_rx") and tap.get("gap_ms") is not None:
        t1 = tap["t_rx"] - cfg["tap_lead"]
        t2 = t1 + tap["gap_ms"] / 1000
        need = t2 + cfg["tap_win"]
        # wait (briefly) until every phone's samples cover tap 2 - but not for a phone whose motion
        # stream has stopped (screen off, no sensor): it would hold up every selection by `wait`
        now_wall = time.time()
        live_imu = [p for p in phones if p.imu is not None and now_wall - p.imu.latest_t <= IMU_STALE]
        while time.monotonic() - t_arrive < cfg["wait"]:
            if all(p.imu.latest_t >= need for p in live_imu):
                break
            await asyncio.sleep(0.02)
        taps_t = list(rt["tap_times"])
        for p in phones:
            r = {"id": p.id, "name": p.name, "score": None}
            if p.imu is None or p not in live_imu:
                r["status"] = "no motion data"
            elif p.imu.moving_between(t1 - MOVE_MARGIN, t2 + 0.3):
                r["status"] = "moving"
            elif p.imu.latest_t < need:
                r["status"] = "late"
            else:
                q = p.imu.quiet(taps_t, cfg["tap_win"])
                if q is None:
                    r["status"] = "warming up"
                else:
                    resp = p.imu.response(t1, t2, cfg["tap_win"])
                    if resp["acc"] is None:
                        r["status"] = "no data"
                    else:
                        sa, sg = resp["acc"] / q["acc"], resp["gyro"] / q["gyro"]
                        r.update(status="ok", score=round(max(sa, sg), 2), acc=round(resp["acc"], 3),
                                 gyro=round(resp["gyro"], 2), acc_q=round(q["acc"], 3),
                                 gyro_q=round(q["gyro"], 2), by="acc" if sa >= sg else "gyro",
                                 lag_ms=resp["lag_ms"])
            results[p.id] = r

    ranked = sorted((r for r in results.values() if r["score"] is not None),
                    key=lambda r: r["score"], reverse=True)
    best = ranked[0] if ranked else None
    second = ranked[1] if len(ranked) > 1 else None
    prev_id = rt["selection"]["id"] if rt["selection"] else None
    chosen, rule, diff = None, None, None
    if best and (best["score"] >= cfg["lone_ratio"] if second is None else
                 best["score"] >= cfg["win_ratio"] and best["score"] >= cfg["lead_ratio"] * max(second["score"], 1e-9)):
        chosen, rule = app["phones"][best["id"]], "motion"
        chosen.learn(tap["angle"])
    else:
        moving = {pid for pid, r in results.items() if r["status"] == "moving"}
        cands = [(abs(ang_diff(tap["angle"], p.learned)), p) for p in phones
                 if p.learned is not None and p.id not in moving]
        if cands:
            d, p = min(cands, key=lambda x: x[0])
            if d <= ZONE_DEG:
                chosen, rule, diff = p, "direction", round(d, 1)
        if chosen is None:
            cur = app["phones"].get(prev_id) if prev_id else None
            if cur is not None and cur.online:
                chosen, rule = cur, "kept"
            else:
                rule = "none"

    decided = time.monotonic()
    rt["selection"] = {
        "id": chosen.id if chosen else None,
        "rule": rule,
        "tap_n": tap["n"],
        "tap_angle": tap["angle"],
        "diff": diff,
        "scores": sorted(results.values(), key=lambda r: -(r["score"] or -1)),
        "best": best["name"] if best else None,
        "best_score": best["score"] if best else None,
        "second": second["name"] if second else None,
        "second_score": second["score"] if second else None,
        "wait_ms": round((decided - t_arrive) * 1000),
        "tap1_to_decision_ms": round((time.time() - t1) * 1000) if t1 else None,
        "candidates": len(phones),
        "t": round(time.time(), 3),
    }
    sel = rt["selection"]
    log_event(app, "select", mode="motion", tap=tap["n"], source=tap["source"], angle=tap["angle"],
              phone=chosen.name if chosen else None, phone_id=chosen.id if chosen else None, rule=rule,
              best=sel["best"], best_score=sel["best_score"], second=sel["second"],
              second_score=sel["second_score"], diff=diff, wait_ms=sel["wait_ms"],
              tap1_to_decision_ms=sel["tap1_to_decision_ms"], candidates=len(phones),
              learned={p.name: p.learned for p in phones if p.learned is not None},
              scores={r["name"]: {k: r.get(k) for k in ("status", "score", "acc", "gyro", "acc_q",
                                                          "gyro_q", "by", "lag_ms")}
                      for r in results.values()},
              changed=(chosen.id if chosen else None) != prev_id)
    await tell_selection(app)
    return chosen


async def select_first_phone(app, phone):
    """Motion mode: the first phone to join is live, so a phone is always streaming."""
    if app["cfg"]["select"] != "motion" or app["rt"]["selection"] is not None:
        return
    app["rt"]["selection"] = {"id": phone.id, "rule": "first", "tap_n": None, "tap_angle": None,
                              "diff": None, "scores": [], "t": round(time.time(), 3)}
    log_event(app, "select", mode="motion", phone=phone.name, phone_id=phone.id, rule="first")
    await tell_selection(app)


async def select_for_tap(app, tap):
    if app["cfg"]["select"] == "motion":
        return await select_motion(app, tap)
    return await select_calibration(app, tap)


# ------------------------------------------------------------------- taps ----

def num(x, nd=1):
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return round(v, nd) if math.isfinite(v) else None


async def report_felt(app, tap, t_tap):
    """After the phones' samples have arrived: how strongly did each phone feel this tap?"""
    await asyncio.sleep(FELT_DELAY)
    felt = {}
    for p in app["phones"].values():
        if p.imu is not None and p.online:
            f = p.imu.felt(t_tap)
            if f is not None:
                felt[p.id] = {"name": p.name, **f}
    if not felt:
        return
    ranked = sorted(felt.values(), key=lambda f: f["peak"], reverse=True)
    log_event(app, "tap_felt", tap=tap["n"], kind=tap["kind"], angle=tap["angle"], use=tap["use"],
              strongest=ranked[0]["name"],
              phones={f["name"]: {k: f[k] for k in ("peak", "base", "ratio", "gyro_peak")} for f in ranked})
    msg = json.dumps({"type": "felt", "tap": tap["n"], "angle": tap["angle"], "kind": tap["kind"],
                      "phones": ranked})
    for ws in list(app["dashboards"]):
        try:
            await ws.send_str(msg)
        except Exception:
            app["dashboards"].discard(ws)


async def ingest_tap(app, data, source):
    """One tap from the puck bridge or the dashboard simulator -> log + dashboards."""
    angle = num(data.get("angle"))
    if angle is None:
        return None
    now = time.time()
    t_puck = num(data.get("t"), 3)
    app["rt"]["tap_count"] += 1
    tap = {
        "n": app["rt"]["tap_count"],
        "source": source,
        "kind": "single" if data.get("kind") == "single" else "double",
        "angle": round(angle % 360, 1),
        "tap1": num(data.get("tap1")),
        "tap2": num(data.get("tap2")),
        "disagree": num(data.get("disagree")),
        "gap_ms": num(data.get("gap_ms"), 0),
        "event_id": data.get("event_id"),
        "mode": data.get("mode"),
        "led_width": data.get("led_width"),
        "t": round(now, 3),
        # capture received on the laptop -> tap reached the server (same clock)
        "bridge_ms": round((now - t_puck) * 1000, 1) if source == "puck" and t_puck else None,
        "t_rx": t_puck if source == "puck" else None,     # capture arrived on the laptop
        "use": None,
    }
    if tap["t_rx"]:
        app["rt"]["tap_times"].append(tap["t_rx"])     # left out of the phones' quiet levels
    if await cal_add_tap(app, tap):
        tap["use"] = "calibration"
    elif tap["kind"] == "double":
        chosen = await select_for_tap(app, tap)
        tap["use"] = "select"
        tap["selected"] = chosen.name if chosen else None
        tap["sel_diff"] = app["rt"]["selection"]["diff"]
        tap["rule"] = app["rt"]["selection"].get("rule")
    app["taps"].append(tap)
    log_event(app, "tap", **{k: v for k, v in tap.items() if v is not None and k != "t"})
    msg = json.dumps({"type": "tap", "tap": tap})
    for ws in list(app["dashboards"]):
        try:
            await ws.send_str(msg)
        except Exception:
            app["dashboards"].discard(ws)
    if tap["use"] == "select":
        await broadcast(app)                       # banner + highlighted phone
    if tap["t_rx"]:
        asyncio.create_task(report_felt(app, tap, tap["t_rx"]))
    return tap


# --------------------------------------------------------------- handlers ----

async def root(request):
    if is_local(request):
        raise web.HTTPFound("/dashboard")
    return web.Response(text="Scan the QR code on the laptop to join.")


async def dashboard(request):
    if not is_local(request):
        raise web.HTTPForbidden(text="The dashboard is only available on the laptop.")
    return web.FileResponse(STATIC / "dashboard.html", headers={"Cache-Control": "no-store"})


async def join_page(request):
    return web.FileResponse(STATIC / "phone.html", headers={"Cache-Control": "no-store"})


async def qr_svg(request):
    if not is_local(request):
        raise web.HTTPForbidden()
    url = join_url(request.app)
    if not url:
        raise web.HTTPServiceUnavailable(text="tunnel not ready yet")
    img = qrcode.make(url, image_factory=qrcode.image.svg.SvgPathImage, box_size=10, border=2)
    return web.Response(body=img.to_string(), content_type="image/svg+xml",
                        headers={"Cache-Control": "no-store"})


async def api_state(request):
    if not is_local(request):
        raise web.HTTPForbidden()
    return web.json_response(state(request.app))


async def api_live(request):
    """Laptop only, for Hearth's voice glow (mode 4): the selected phone's speech beats so far (count)
    and its smoothed speech-band level (dBFS), plus the plain level of its newest 100 ms.
    level_db / speech_db are None when nobody is selected or the phone is not streaming."""
    if not is_local(request):
        raise web.HTTPForbidden()
    app = request.app
    sel = app["rt"]["selection"]
    p = app["phones"].get(sel["id"]) if sel and sel.get("id") else None
    a = p.audio if p is not None else None
    streaming = bool(a is not None and a.ws is not None and time.monotonic() - a.last_rx < 1.0)
    return web.json_response({"id": p.id if p else None, "streaming": streaming,
                              "level_db": a.live_db() if streaming else None,
                              "speech_db": round(a.speech_db, 1) if streaming else None,
                              "beats": a.beats_n if a is not None else 0})


async def api_tap(request):
    if not is_local(request):
        raise web.HTTPForbidden()
    try:
        data = await request.json()
    except Exception:
        raise web.HTTPBadRequest(text="expected JSON")
    app = request.app
    app["rt"]["puck_seen"] = time.monotonic()
    if not app["rt"]["puck_was_online"]:
        app["rt"]["puck_was_online"] = True
        log_event(app, "puck_online")
        await broadcast(app)
    if data.get("mode") is not None:                  # Hearth's LED mode (bridge: foot double tap = next)
        old = app["rt"]["hearth_mode"] or {}
        m = {"n": data.get("mode"),
             "name": str(data.get("mode_name") or (old.get("name", "") if old.get("n") == data.get("mode") else ""))}
        if m != app["rt"]["hearth_mode"]:
            app["rt"]["hearth_mode"] = m
            await broadcast(app)
    if data.get("kind") == "heartbeat":
        return web.json_response({"ok": True})
    if data.get("kind") == "gesture":                 # not a speaker cue: log it and show it
        log_event(app, "gesture", gesture=data.get("gesture"), foot=data.get("foot"), score=data.get("score"),
                  mode=data.get("mode"), mode_name=data.get("mode_name"), event_id=data.get("event_id"))
        msg = json.dumps({"type": "gesture", "gesture": data.get("gesture"), "foot": data.get("foot"),
                          "mode": data.get("mode"), "mode_name": data.get("mode_name"), "t": round(time.time(), 3)})
        for ws in list(app["dashboards"]):
            try:
                await ws.send_str(msg)
            except Exception:
                app["dashboards"].discard(ws)
        return web.json_response({"ok": True, "led": False, "balance": balance(app)})
    tap = await ingest_tap(app, data, "puck")
    if tap is None:
        raise web.HTTPBadRequest(text="tap needs an angle")
    # The bridge moves the LED (the cue to speak) only after this reply, so the selection
    # (and, from step 6, the audio switch) is already done by now.
    # led False: calibration taps must not look like a speaker cue
    return web.json_response({"ok": True, "n": tap["n"], "selected": tap.get("selected"), "balance": balance(app),
                              "led": tap["use"] != "calibration"})


async def ws_phone(request):
    app = request.app
    ws = web.WebSocketResponse(heartbeat=10)
    await ws.prepare(request)

    if request.query.get("t") != app["token"]:
        log_event(app, "join_rejected", reason="bad token")
        await ws.close(code=4001, message=b"bad token")
        return ws

    phone = None
    try:
        async for msg in ws:
            if msg.type != WSMsgType.TEXT:
                continue
            try:
                data = json.loads(msg.data)
            except ValueError:
                continue
            kind = data.get("type")

            if kind == "join":
                pid = str(data.get("id") or "")[:64]
                if not pid:
                    await ws.close(code=4002, message=b"no id")
                    break
                name = clean_name(data.get("name"))
                phone = app["phones"].get(pid)
                if phone is None:
                    phone = Phone(pid, name, COLOURS[len(app["phones"]) % len(COLOURS)])
                    apply_saved_calibration(app, phone)
                    app["phones"][pid] = phone
                    log_event(app, "phone_new", id=pid, name=name)
                old = phone.ws
                phone.ws = ws                      # set first, so the old socket's
                if old is not None and not old.closed:   # cleanup leaves us online
                    await old.close(code=4003, message=b"replaced")
                phone.name = name
                phone.online = True
                phone.visible = True
                phone.ua = short_ua(data.get("ua"))
                phone.connected_at = time.time()
                phone.last_pong = time.monotonic()
                await ws.send_json({"type": "welcome", "id": pid, "name": name,
                                    "colour": phone.colour, "angle": phone.angle,
                                    "select": app["cfg"]["select"], "audio": audio_msg(app),
                                    **live_msg(app, phone)})
                log_event(app, "phone_join", id=pid, name=name, ua=phone.ua)
                await select_first_phone(app, phone)
                await broadcast(app)

            elif phone is None:
                continue                            # must join first

            elif kind == "pong":
                try:
                    t, st, pt = float(data["t"]), float(data["st"]), float(data["pt"])
                except (KeyError, TypeError, ValueError):
                    continue
                # perf_counter: sub-microsecond on Windows (monotonic ticks every ~15.6 ms)
                rtt = time.perf_counter() - t
                phone.last_pong = time.monotonic()
                phone.rtt_ms = rtt * 1000
                phone.sync.append((rtt, pt - (st + rtt / 2)))
                # the ping with the shortest round trip was least delayed by
                # queueing, so its offset estimate is the most trustworthy
                phone.offset_ms = min(phone.sync)[1] * 1000

            elif kind == "rename":
                phone.name = clean_name(data.get("name"))
                await ws.send_json({"type": "welcome", "id": phone.id, "name": phone.name,
                                    "colour": phone.colour, "angle": phone.angle,
                                    "select": app["cfg"]["select"], "audio": audio_msg(app),
                                    **live_msg(app, phone)})
                log_event(app, "phone_rename", id=phone.id, name=phone.name)
                await broadcast(app)

            elif kind == "imu":
                if phone.imu is None:
                    phone.imu = ImuIn(phone, rec_folder(app))
                    log_event(app, "imu_start", id=phone.id, name=phone.name, file=phone.imu.path.name)
                samples = data.get("s")
                if isinstance(samples, list) and phone.imu.add(samples[:500], phone.offset_ms):
                    # picked up or slid: its learned direction no longer holds
                    had = phone.learned
                    phone.forget_direction()
                    log_event(app, "phone_moved", id=phone.id, name=phone.name, forgot_direction=had)
                    await broadcast(app)

            elif kind == "calibrate":
                await cal_start(app, phone)

            elif kind == "cal_cancel":
                c = cal_active(app)
                if c and c["phone_id"] == phone.id:
                    await cal_stop(app, "cancelled")

            elif kind == "visibility":
                phone.visible = data.get("state") == "visible"
                log_event(app, "phone_visibility", id=phone.id, name=phone.name,
                          state=data.get("state"))
                await broadcast(app)
    finally:
        if phone is not None and phone.ws is ws:
            phone.ws = None
            phone.online = False
            c = cal_active(app)
            if c and c["phone_id"] == phone.id:
                await cal_stop(app, "phone disconnected")
            log_event(app, "phone_leave", id=phone.id, name=phone.name)
            await broadcast(app)
    return ws


def audio_msg(app):
    """Tells a phone what to send: 'haptic' (process on the phone) or 'raw' (16 kHz audio)."""
    return {"format": app["cfg"]["audio"], "gate_db": app["cfg"]["gate_db"]}


async def ws_audio(request):
    app = request.app
    ws = web.WebSocketResponse(heartbeat=10, max_msg_size=64 * 1024)
    await ws.prepare(request)
    if request.query.get("t") != app["token"]:
        await ws.close(code=4001, message=b"bad token")
        return ws
    phone = app["phones"].get(str(request.query.get("id") or ""))
    if phone is None:
        await ws.close(code=4004, message=b"join first")
        return ws
    if phone.audio is None:
        phone.audio = AudioIn(phone, rec_folder(app), app["cfg"]["audio"])
        phone.audio.wav = open_wav(phone.audio.path, phone.audio.rate)
    a = phone.audio
    old = a.ws
    a.ws, a.last_seq = ws, None           # a restarted mic starts its sequence again
    if old is not None and not old.closed:
        await old.close(code=4003, message=b"replaced")
    log_event(app, "audio_start", id=phone.id, name=phone.name, file=a.path.name)
    try:
        async for msg in ws:
            if msg.type == WSMsgType.BINARY:
                if len(msg.data) != HDR.size + a.payload:
                    a.bad += 1
                    if a.bad == 1:                # e.g. the phone has an old page cached
                        log_event(app, "audio_bad_frames", id=phone.id, name=phone.name,
                                  got=len(msg.data), want=HDR.size + a.payload, fmt=a.fmt)
                    continue
                pt_ms, seq = HDR.unpack_from(msg.data)
                a.add(seq, pt_ms, msg.data[HDR.size:], phone.offset_ms)
            elif msg.type == WSMsgType.TEXT:
                try:
                    a.info = json.loads(msg.data)
                    log_event(app, "audio_info", id=phone.id, name=phone.name, **{
                        k: v for k, v in a.info.items()
                        if k in ("inRate", "processing", "settings", "format", "outRate", "gate_db")})
                except ValueError:
                    pass
    finally:
        if a.ws is ws:
            a.ws = None
            log_event(app, "audio_stop", id=phone.id, name=phone.name, fmt=a.fmt,
                      received=a.received, lost=a.lost, dropped=a.dropped, bad=a.bad,
                      bytes_per_s=round(a.bytes / (a.received * FRAME_S)) if a.received else None,
                      gate_open_pct=round(100 * a.gate_open / a.received, 1)
                      if a.fmt == "haptic" and a.received else None)
    return ws


async def ws_dash(request):
    if not is_local(request):
        raise web.HTTPForbidden()
    app = request.app
    ws = web.WebSocketResponse(heartbeat=10)
    await ws.prepare(request)
    app["dashboards"].add(ws)
    await ws.send_str(json.dumps(state(app)))
    try:
        async for msg in ws:
            if msg.type != WSMsgType.TEXT:
                continue
            try:
                data = json.loads(msg.data)
            except ValueError:
                continue
            if data.get("type") == "sim_tap":
                await ingest_tap(app, data, "sim")
            elif data.get("type") == "clear_cal":
                p = app["phones"].get(str(data.get("id")))
                if p is not None:
                    p.forget_direction()
                    await cal_clear(app, p)
            elif data.get("type") == "reset_balance":
                bal_reset(app)
                log_event(app, "balance_reset")
                await broadcast(app)
            elif data.get("type") == "forget":
                p = app["phones"].get(str(data.get("id")))
                if p is not None and not p.online:
                    del app["phones"][p.id]
                    log_event(app, "phone_forget", id=p.id, name=p.name)
                    await broadcast(app)
    finally:
        app["dashboards"].discard(ws)
    return ws


# ------------------------------------------------------ background tasks ----

async def ping_loop(app):
    while True:
        await asyncio.sleep(PING_EVERY)
        for p in list(app["phones"].values()):
            if p.ws is not None and not p.ws.closed:
                try:
                    await p.ws.send_json({"type": "ping",
                                          "t": time.perf_counter(), "st": time.time()})
                except Exception:
                    pass
        if app["rt"]["cal"] and not cal_active(app):
            await cal_stop(app, f"timed out - {CAL_TAPS} taps not received within {CAL_WINDOW:.0f} s")
        if app["rt"]["puck_was_online"] and not puck_online(app):
            app["rt"]["puck_was_online"] = False
            log_event(app, "puck_offline")
        await broadcast(app)


async def audio_router(app):
    """Every 20 ms: one frame from the selected phone (or silence) -> listener.wav.
    Paced by perf_counter, not by sleep, because Windows sleeps in ~15.6 ms steps."""
    rt = app["rt"]
    silence = fmt_spec(app["cfg"]["audio"])[2]
    haptic = rt.get("haptic")
    t0, emitted, current, primed = time.perf_counter(), 0, None, False
    while True:
        await asyncio.sleep(0.01)
        due = int((time.perf_counter() - t0) / FRAME_S) - emitted
        if due <= 0:
            continue
        if due > 50:                       # the laptop stalled (e.g. asleep): skip ahead
            emitted += due - 1
            due = 1
        for _ in range(due):
            emitted += 1
            sel = rt["selection"]["id"] if rt["selection"] else None
            # unselected phones: keep only the freshest audio, ready for a switch
            for p in app["phones"].values():
                if p.audio is not None and p.id != sel:
                    while len(p.audio.q) > JB_TARGET:
                        p.audio.q.popleft()
            if sel != current:
                p = app["phones"].get(sel) if sel else None
                log_event(app, "listen_switch", to=p.name if p else None, id=sel,
                          listener_t=round(rt["listener_frames"] * FRAME_S, 2))
                current, primed = sel, True    # its buffer is already JB_TARGET deep
            p = app["phones"].get(sel) if sel else None
            a = p.audio if p else None
            frame = silence
            if a is not None:
                if len(a.q) > JB_MAX:
                    while len(a.q) > JB_TARGET:
                        a.q.popleft()
                        a.dropped += 1
                if not primed and len(a.q) >= JB_TARGET:
                    primed = True
                if primed:
                    if a.q:
                        frame = a.q.popleft()
                    else:
                        primed = False
                        a.underruns += 1
            if rt["listener"] is not None:
                rt["listener"].writeframes(frame)
                rt["listener_frames"] += 1
            if haptic is not None:
                haptic.push(frame)
        rt["listening"] = current


async def audio_status(app):
    """Levels, delay and loss per phone to the dashboards, 4 times a second."""
    while True:
        await asyncio.sleep(0.25)
        if not app["dashboards"]:
            for p in app["phones"].values():
                if p.audio:
                    p.audio.report()
            continue
        phones = {}
        for p in app["phones"].values():
            if p.audio is None and p.imu is None:
                continue
            r = p.audio.report() if p.audio is not None else {"streaming": False}
            r["imu_hz"] = p.imu.rate() if p.imu is not None else None
            phones[p.id] = r
        msg = json.dumps({"type": "audio", "phones": phones, "listening": app["rt"]["listening"],
                          "recording": str(app["rt"]["rec_dir"]) if app["rt"]["rec_dir"] else None})
        for ws in list(app["dashboards"]):
            try:
                await ws.send_str(msg)
            except Exception:
                app["dashboards"].discard(ws)


async def read_tunnel(app, proc):
    async for raw in proc.stderr:
        line = raw.decode(errors="replace").rstrip()
        if app["rt"]["public_base"] is None:
            m = TUNNEL_RE.search(line)
            if m:
                app["rt"]["public_base"] = m.group(0)
                log_event(app, "tunnel_up", url=m.group(0))
                print(f"\n  Phones join at:  {join_url(app)}")
                print("  (a new tunnel can take ~30 s to become reachable)\n")
                await broadcast(app)
        if " ERR " in line:
            print("  [cloudflared] " + line)
    log_event(app, "tunnel_exit", code=await proc.wait())


async def background(app):
    c = app["cfg"]
    app["rt"]["haptic"] = None
    if c["audio"] == "haptic":
        h = HapticOut(c["haptic_device"], c["haptic_gain"])
        msg = h.start()
        print("  " + msg)
        log_event(app, "haptic_out", msg=msg)
        app["rt"]["haptic"] = h if h.stream is not None else None
    app["rt"]["ping_task"] = asyncio.create_task(ping_loop(app))
    app["rt"]["router_task"] = asyncio.create_task(audio_router(app))
    app["rt"]["status_task"] = asyncio.create_task(audio_status(app))
    proc = None
    if app["rt"]["mode"] == "tunnel" and app["rt"]["public_base"] is None:
        exe = shutil.which("cloudflared") or (
            str(CLOUDFLARED_FALLBACK) if CLOUDFLARED_FALLBACK.exists() else None)
        if exe is None:
            print("  !! cloudflared not found - install it or reopen the terminal. "
                  "Falling back to local mode.")
            app["rt"]["mode"] = "local"
            app["rt"]["public_base"] = f"http://{lan_ip()}:{PORT}"
        else:
            proc = await asyncio.create_subprocess_exec(
                exe, "tunnel", "--url", f"http://127.0.0.1:{PORT}",
                stdout=asyncio.subprocess.DEVNULL, stderr=asyncio.subprocess.PIPE)
            app["rt"]["tunnel_task"] = asyncio.create_task(read_tunnel(app, proc))
            print("  Starting cloudflared tunnel...")
    yield
    for k in ("ping_task", "router_task", "status_task"):
        app["rt"][k].cancel()
    if app["rt"]["haptic"] is not None:
        log_event(app, "haptic_stop", **app["rt"]["haptic"].stats())
        app["rt"]["haptic"].stop()
    for p in app["phones"].values():
        if p.audio is not None and p.audio.wav is not None:
            p.audio.wav.close()
        if p.imu is not None:
            p.imu.f.close()
    if app["rt"]["listener"] is not None:
        app["rt"]["listener"].close()
        print(f"  Recordings saved in {app['rt']['rec_dir']}")
    if proc is not None and proc.returncode is None:
        proc.terminate()
        try:
            await asyncio.wait_for(proc.wait(), 5)
        except asyncio.TimeoutError:
            proc.kill()


async def close_sockets(app):
    for p in app["phones"].values():
        if p.ws is not None and not p.ws.closed:
            await p.ws.close(code=1001, message=b"server shutting down")
    for p in app["phones"].values():
        if p.audio is not None and p.audio.ws is not None and not p.audio.ws.closed:
            await p.audio.ws.close(code=1001, message=b"server shutting down")
    for ws in list(app["dashboards"]):
        await ws.close(code=1001, message=b"server shutting down")


# ------------------------------------------------------------------- main ----

def main():
    ap = argparse.ArgumentParser(description="Hearth server (HERD phone link)")
    ap.add_argument("--tunnel", action="store_true",
                    help="start a cloudflared quick tunnel and use its https address")
    ap.add_argument("--public-url",
                    help="base address to put in the QR code (overrides the default)")
    ap.add_argument("--select", choices=("motion", "calibration"), default="motion",
                    help="how a double tap picks the phone: motion = the phone that felt it most "
                         "(no set-up, default); calibration = Calibrate button + 3 taps per phone")
    ap.add_argument("--win-ratio", type=float, default=WIN_RATIO,
                    help="motion: winner must feel the tap >= this x its quiet level (default 2)")
    ap.add_argument("--lead-ratio", type=float, default=LEAD_RATIO,
                    help="motion: and >= this x the runner-up (default 1.5)")
    ap.add_argument("--lone-ratio", type=float, default=LONE_RATIO,
                    help="motion: a phone voting alone needs >= this x its quiet level (default 4)")
    ap.add_argument("--tap-lead", type=float, default=TAP_LEAD,
                    help="motion: tap 1 before the capture arrives, s (T100: 0.551)")
    ap.add_argument("--tap-win", type=float, default=TAP_WIN,
                    help="motion: +- window around each predicted tap time, s (default 0.10)")
    ap.add_argument("--wait", type=float, default=MOTION_WAIT,
                    help="motion: longest wait for the phones' samples, s (default 1.0)")
    ap.add_argument("--audio", choices=("haptic", "raw"), default="haptic",
                    help="haptic = phones send only the Ohm stone's 1 kHz vibration signal (filtered on "
                         "the phone, default); raw = phones send 16 kHz microphone audio")
    ap.add_argument("--gate-db", type=float, default=GATE_DB,
                    help="haptic: phone noise gate opens this many dB above the background (0 = off, default 12)")
    ap.add_argument("--haptic-device", default="auto",
                    help="haptic output: auto (DualSense if plugged in), default (laptop speakers), none, "
                         "a device number or part of its name")
    ap.add_argument("--haptic-boost", type=float, default=0.0,
                    help="haptic: extra gain in dB on top of the stone's x9.6 (default 0)")
    args = ap.parse_args()

    app = web.Application()
    app["token"] = secrets.token_urlsafe(6)
    app["phones"] = {}
    app["dashboards"] = set()
    app["taps"] = deque(maxlen=TAP_HISTORY)
    app["cfg"] = {"select": args.select, "win_ratio": args.win_ratio, "lead_ratio": args.lead_ratio,
                  "lone_ratio": args.lone_ratio,
                  "tap_lead": args.tap_lead, "tap_win": args.tap_win, "wait": args.wait,
                  "audio": args.audio, "gate_db": args.gate_db or 0, "haptic_device": args.haptic_device,
                  "haptic_gain": STONE_GAIN * 10 ** (args.haptic_boost / 20)}
    app["rt"] = {}                                 # state that changes while running
    app["rt"]["tap_times"] = deque(maxlen=100)     # capture arrival times of recent puck taps
    app["rt"]["hearth_mode"] = None                # {"n": 1, "name": "quiet"} as reported by the bridge
    app["rt"]["tap_count"] = 0
    app["rt"]["cal"] = None
    app["rt"]["selection"] = None                  # result of the last selection double tap
    app["rt"]["bal"] = {"since": time.time(), "secs": {}, "cur": None, "cur_t": time.time()}   # talk balance
    app["rt"]["rec_dir"] = None                    # recordings folder, made at the first stream
    app["rt"]["listener"] = None                   # listener.wav writer
    app["rt"]["listener_frames"] = 0
    app["rt"]["listening"] = None                  # phone id the router is playing
    app["started"] = time.strftime("%Y%m%d_%H%M%S")
    app["saved_cal"] = load_calibrations()          # mutated in place while running
    app["rt"]["puck_seen"] = None
    app["rt"]["puck_was_online"] = False
    app["rt"]["mode"] = "tunnel" if args.tunnel else "local"
    if args.public_url:
        app["rt"]["public_base"] = args.public_url.rstrip("/")
    elif args.tunnel:
        app["rt"]["public_base"] = None                  # filled in when cloudflared reports it
    else:
        app["rt"]["public_base"] = f"http://{lan_ip()}:{PORT}"
    LOG_DIR.mkdir(exist_ok=True)
    app["log_path"] = LOG_DIR / f"events_{app['started']}.jsonl"

    app.router.add_get("/", root)
    app.router.add_get("/dashboard", dashboard)
    app.router.add_get("/join", join_page)
    app.router.add_get("/qr.svg", qr_svg)
    app.router.add_get("/api/state", api_state)
    app.router.add_post("/api/tap", api_tap)
    app.router.add_get("/api/live", api_live)
    app.router.add_get("/ws/phone", ws_phone)
    app.router.add_get("/ws/audio", ws_audio)
    app.router.add_get("/ws/dash", ws_dash)
    app.router.add_static("/static", STATIC)      # brand stylesheet, fonts, wordmark
    app.cleanup_ctx.append(background)
    app.on_shutdown.append(close_sockets)

    print("Hearth server (HERD)")
    print(f"  Dashboard (this laptop):  http://localhost:{PORT}/dashboard")
    print(f"  Mode: {app['rt']['mode']}   Event log: {app['log_path']}")
    c = app["cfg"]
    if c["select"] == "motion":
        print(f"  Selection: motion (winner >= {c['win_ratio']:g}x quiet and >= {c['lead_ratio']:g}x runner-up; "
              f"(alone >= {c['lone_ratio']:g}x); else learned direction within {ZONE_DEG:g} deg; else keep current)")
    else:
        print("  Selection: calibration (Calibrate button + 3 taps per phone)")
    if c["audio"] == "haptic":
        print(f"  Audio: haptic - phones send the stone's 80-308 Hz signal at 1 kHz (gate "
              f"{'%g dB' % c['gate_db'] if c['gate_db'] else 'off'}); speech never leaves the phone")
    else:
        print("  Audio: raw 16 kHz microphone audio (--audio raw)")
    if app["rt"]["mode"] == "local":
        print(f"  Phones join at:  {join_url(app)}")
        print(f"  Chrome flag value on each phone:  {app['rt']['public_base']}")
    print("  Ctrl+C to stop\n")
    log_event(app, "server_start", mode=app["rt"]["mode"], **app["cfg"])
    web.run_app(app, host="0.0.0.0", port=PORT, print=None)


if __name__ == "__main__":
    main()

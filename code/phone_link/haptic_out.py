"""haptic_out.py - plays the selected phone's 1 kHz Ohm-stone signal on the PS5 DualSense actuators
(or any sound output, for testing without a controller). Used by server.py in --audio haptic mode.

Chain (laptop side; the filtering itself already ran on the phone, see static/haptic_dsp.js):
  1 kHz int16 -> x gain (stone: x4 mic pre-gain * x2.4 output gain = 9.6, plus --haptic-boost dB)
  -> upsample x48 (zero-stuff, 8th-order Butterworth 400 Hz, same as the phone's anti-alias filter)
  -> hard clip (stone behaviour) -> 48 kHz output.
DualSense over USB = 4-channel device; channels 3-4 are the left / right actuators (ohm_dualsense.py).
Device choice: "auto" = the DualSense if one is plugged in, else no live output (the signal is still
saved in listener.wav); "default" = the laptop's default output (speakers, to check it works);
"none"; a device number; or part of a device name.

Needs numpy, scipy and sounddevice (pip install numpy scipy sounddevice). Without them the server
still runs and only records."""
import threading
from collections import deque

OUT_FS = 48000
UP = 48                                   # 1 kHz -> 48 kHz
# scipy.signal.butter(8, 400, fs=48000, output='sos')
UP_SOS = [
    [1.933101126582e-13, 3.866202253164e-13, 1.933101126582e-13, 1.0, -1.899744544633e+00, 9.023516514558e-01],
    [1.0, 2.0, 1.0, 1.0, -1.913971164919e+00, 9.165977955875e-01],
    [1.0, 2.0, 1.0, 1.0, -1.940827002491e+00, 9.434904886606e-01],
    [1.0, 2.0, 1.0, 1.0, -1.977072685744e+00, 9.797859135321e-01],
]
TARGET = 1920                             # samples (40 ms) kept queued for the sound card
MAX = 4800                                # beyond 100 ms queued, drop back to TARGET (no creeping delay)


def is_controller(name):
    n = name.lower()
    return "dualsense" in n or "wireless controller" in n


class Upsampler:
    """Streaming 1 kHz -> 48 kHz with gain and hard clip. numpy/scipy only, no sound device."""

    def __init__(self, gain):
        import numpy as np
        from scipy import signal
        self.np, self.signal = np, signal
        self.sos = np.array(UP_SOS)
        self.zi = np.zeros((len(UP_SOS), 2))
        self.gain = gain
        self.peak = 0.0
        self.clipped = 0
        self.n = 0

    def run(self, pcm_bytes):
        np = self.np
        x = np.frombuffer(pcm_bytes, dtype="<i2").astype(np.float64) / 32768.0 * self.gain
        z = np.zeros(len(x) * UP)
        z[UP - 1::UP] = x * UP                # keep the 1 kHz energy after zero-stuffing
        y, self.zi = self.signal.sosfilt(self.sos, z, zi=self.zi)
        self.clipped += int(np.count_nonzero(np.abs(y) > 1.0))
        self.n += len(y)
        y = np.clip(y, -1.0, 1.0)
        if len(y):
            self.peak = max(self.peak, float(np.abs(y).max()))
        return y.astype(np.float32)


class HapticOut:
    def __init__(self, device="auto", gain=9.6):
        self.device_arg = device
        self.gain = gain
        self.stream = None
        self.label = "off"
        self.q = deque()
        self.queued = 0
        self.lock = threading.Lock()
        self.underruns = self.drops = self.blocks = 0
        self.up = None

    def start(self):
        """Returns a one-line description of what it is doing."""
        if self.device_arg == "none":
            return "haptic output off (--haptic-device none); signal saved in listener.wav"
        try:
            import sounddevice as sd
            self.up = Upsampler(self.gain)
        except Exception as e:                          # missing package or no PortAudio
            return f"haptic output off ({e.__class__.__name__}: {e}); pip install numpy scipy sounddevice"
        dev = self._pick(sd)
        if dev is None:
            return "no DualSense found: haptic signal saved in listener.wav only (plug it in and restart)"
        info = sd.query_devices(dev)
        self.ctrl = is_controller(info["name"]) and info["max_output_channels"] >= 4
        ch = 4 if self.ctrl else min(2, info["max_output_channels"])
        try:
            self.stream = sd.OutputStream(device=dev, samplerate=OUT_FS, channels=ch, dtype="float32",
                                          latency="low", callback=self._cb)
            self.stream.start()
        except Exception as e:
            self.stream = None
            return f"haptic output failed to open '{info['name']}': {e}"
        self.label = info["name"]
        where = "actuators (channels 3-4)" if self.ctrl else f"{ch} channel(s), testing without a controller"
        return f"haptic output -> {info['name']} [{where}], gain x{self.gain:.2f}"

    def _pick(self, sd):
        devs = sd.query_devices()
        if self.device_arg == "default":
            return sd.default.device[1]
        if isinstance(self.device_arg, str) and self.device_arg.isdigit():
            return int(self.device_arg)
        if self.device_arg != "auto":
            hits = [i for i, d in enumerate(devs)
                    if self.device_arg.lower() in d["name"].lower() and d["max_output_channels"] > 0]
            return hits[0] if hits else None
        hits = [i for i, d in enumerate(devs) if is_controller(d["name"]) and d["max_output_channels"] >= 4]
        for i in hits:                                   # prefer WASAPI, as the DualSense rig does
            if "WASAPI" in sd.query_hostapis(devs[i]["hostapi"])["name"]:
                return i
        return hits[0] if hits else None

    def push(self, pcm_bytes):
        """One 20 ms frame (20 int16 samples at 1 kHz) from the router."""
        if self.stream is None:
            return
        y = self.up.run(pcm_bytes)
        with self.lock:
            self.q.append(y)
            self.queued += len(y)
            if self.queued > MAX:
                while self.queued > TARGET and self.q:
                    self.queued -= len(self.q.popleft())
                    self.drops += 1

    def _cb(self, outdata, frames, t, status):
        outdata.fill(0)
        self.blocks += 1
        got = 0
        with self.lock:
            while got < frames and self.q:
                a = self.q[0]
                n = min(len(a), frames - got)
                if self.ctrl:
                    outdata[got:got + n, 2] = a[:n]
                    outdata[got:got + n, 3] = a[:n]
                else:
                    for c in range(outdata.shape[1]):
                        outdata[got:got + n, c] = a[:n]
                got += n
                self.queued -= n
                if n == len(a):
                    self.q.popleft()
                else:
                    self.q[0] = a[n:]
        if got < frames:
            self.underruns += 1

    def stats(self):
        up = self.up
        return {"device": self.label, "underruns": self.underruns, "drops": self.drops,
                "peak": round(up.peak, 3) if up else None,
                "clipped_pct": round(100 * up.clipped / up.n, 2) if up and up.n else None}

    def stop(self):
        if self.stream is not None:
            try:
                self.stream.stop()
                self.stream.close()
            except Exception:
                pass
            self.stream = None

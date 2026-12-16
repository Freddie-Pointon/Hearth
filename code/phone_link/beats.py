"""beats.py - streaming speech-beat detector (syllable / word onsets) for Hearth's voice glow (mode 4).

Runs on 10 ms steps of 16 kHz phone audio, causal, pure Python (~0.4 % of a core per phone).
Speech band 300-3400 Hz; a beat = the 10 ms level rises >= rise_db above the lowest level of the last
80 ms, while >= gate_db above the background and >= min_db absolute, at least 120 ms after the last
beat. Tuned 13 Dec 2026 on the 14:06 session recordings: 4.4-4.9 beats per s of speech, 1.5-5.7 per
minute in quiet stretches (min_db -45 removed most false beats: ~50 per minute without it).
`level` = smoothed speech-band level (dB), used for the glow's brightness."""
import math

class BeatDetector:
    HOP = 160                    # 10 ms at 16 kHz
    def __init__(self, rise_db=6.0, gate_db=12.0, look_ms=80, refractory_ms=120, min_db=-45.0, fs=16000):
        self.rise, self.gate, self.min_db = rise_db, gate_db, min_db
        self.look = max(1, look_ms // 10)
        self.refr = refractory_ms / 1000
        # speech band 300-3400 Hz: 2nd-order high-pass + 2nd-order low-pass (biquads, RBJ)
        self.bq = [self._biquad("hp", 300, fs), self._biquad("lp", 3400, fs)]
        self.state = [[0.0] * 4 for _ in self.bq]
        self.hist = []                       # last `look` frame levels (dB)
        self.floor = None                    # background level tracker (dB)
        self.t = 0.0
        self.last_beat = -1e9
        self.level = -120.0                  # smoothed speech level (dB) for brightness
        self.buf = []

    @staticmethod
    def _biquad(kind, f0, fs, q=0.707):
        w = 2 * math.pi * f0 / fs; al = math.sin(w) / (2 * q); c = math.cos(w)
        if kind == "hp":
            b = [(1 + c) / 2, -(1 + c), (1 + c) / 2]
        else:
            b = [(1 - c) / 2, 1 - c, (1 - c) / 2]
        a0, a1, a2 = 1 + al, -2 * c, 1 - al
        return [b[0] / a0, b[1] / a0, b[2] / a0, a1 / a0, a2 / a0]

    def _filter(self, x):
        for (b0, b1, b2, a1, a2), st in zip(self.bq, self.state):
            out = []
            x1, x2, y1, y2 = st
            for v in x:
                y = b0 * v + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2
                x2, x1, y2, y1 = x1, v, y1, y
                out.append(y)
            st[:] = [x1, x2, y1, y2]
            x = out
        return x

    def feed(self, samples):
        """samples: int16 values. Returns the times (s) of beats found in this chunk."""
        beats = []
        self.buf.extend(samples)
        while len(self.buf) >= self.HOP:
            fr, self.buf = self.buf[:self.HOP], self.buf[self.HOP:]
            y = self._filter([v / 32768 for v in fr])
            e = sum(v * v for v in y) / self.HOP
            db = 10 * math.log10(e) if e > 1e-12 else -120.0
            self.t += self.HOP / 16000
            # background: falls fast to quiet frames, rises slowly (~3 dB/s) so speech doesn't lift it
            if self.floor is None:
                self.floor = db
            self.floor = db if db < self.floor else self.floor + 0.03
            self.level += (0.5 if db > self.level else 0.1) * (db - self.level)
            ref = min(self.hist) if self.hist else db
            if (db - ref >= self.rise and db >= self.floor + self.gate and db >= self.min_db
                    and self.t - self.last_beat >= self.refr):
                beats.append(self.t)
                self.last_beat = self.t
            self.hist.append(db)
            if len(self.hist) > self.look:
                self.hist.pop(0)
        return beats

/* haptic_dsp.js - Hearth's on-phone processing (13 Dec 2026): the phone sends the Ohm stone's
 * vibration signal instead of its microphone audio.
 *
 * Per 20 ms frame of 16 kHz mic audio (320 samples, -1..1):
 *   1. level     : broadband level of the frame (dBFS)               -> dashboard level, Hearth glow width
 *   2. beats     : speech-beat detector, a line-for-line port of beats.py (300-3400 Hz band)
 *                                                                     -> Hearth voice glow (mode 4)
 *   3. stone DSP : the DEAF stone firmware biquads at 16 kHz, unchanged (prior HERD work):
 *                  2nd-order high-pass 80 Hz (Q 0.707) + 2nd-order low-pass ~308 Hz (Q ~0.725)
 *   4. gate      : the DualSense rig's adaptive noise gate (ohm_lowlatency.py), detector in the
 *                  speech band, opens gateDb above the tracked background
 *   5. anti-alias: 8th-order Butterworth low-pass 400 Hz (stone + this: -25 dB at 500 Hz,
 *                  -85 dB at 1 kHz, -149 dB at 2 kHz)
 *   6. decimate  : keep every 16th sample -> 1 kHz. Nothing above 500 Hz exists in what is sent,
 *                  so the speech band (roughly 1-4 kHz) never leaves the phone.
 * Output: 20 int16 samples per frame (40 bytes, vs 640 bytes of 16 kHz audio).
 * The stone's gain (x4 mic pre-gain, x2.4 output gain) and hard clip are applied on the laptop,
 * where they can be tuned; they are linear up to the clip, so the order doesn't matter below it.
 */
(function (root) {
  'use strict';
  const FS = 16000, FRAME = 320, DECIM = 16, OUT = FRAME / DECIM;     // 20 samples @ 1 kHz

  // DEAF stone firmware coefficients (16 kHz): b0, b1, b2, a1, a2
  const STONE = [
    [0.97803048, -1.95606096, 0.97803048, -1.95557824, 0.95654368],  // HPF 80 Hz
    [0.00336526, 0.00673051, 0.00336526, -1.83307253, 0.84653354],   // LPF ~308 Hz
  ];
  // scipy.signal.butter(8, 400, fs=16000, output='sos'), a0 = 1 dropped
  const AA = [
    [9.835591130971e-10, 1.967118226194e-09, 9.835591130971e-10, -1.712612853374e+00, 7.339607880173e-01],
    [1, 2, 1, -1.748011893242e+00, 7.698010813704e-01],
    [1, 2, 1, -1.817423776993e+00, 8.400781929836e-01],
    [1, 2, 1, -1.916875834814e+00, 9.407699332149e-01],
  ];

  // cascade of biquads, direct form I (same form as scipy sosfilt's results), state kept per section
  class Cascade {
    constructor(sos) { this.sos = sos; this.st = sos.map(() => new Float64Array(4)); }
    run(x) {                                   // x: Float64Array, filtered in place
      for (let k = 0; k < this.sos.length; k++) {
        const [b0, b1, b2, a1, a2] = this.sos[k], s = this.st[k];
        let x1 = s[0], x2 = s[1], y1 = s[2], y2 = s[3];
        for (let i = 0; i < x.length; i++) {
          const v = x[i], y = b0 * v + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2;
          x2 = x1; x1 = v; y2 = y1; y1 = y; x[i] = y;
        }
        s[0] = x1; s[1] = x2; s[2] = y1; s[3] = y2;
      }
      return x;
    }
  }

  // ---- port of beats.py (keep the two in step) ----
  function rbj(kind, f0, fs, q) {
    const w = 2 * Math.PI * f0 / fs, al = Math.sin(w) / (2 * q), c = Math.cos(w);
    const b = kind === 'hp' ? [(1 + c) / 2, -(1 + c), (1 + c) / 2] : [(1 - c) / 2, 1 - c, (1 - c) / 2];
    const a0 = 1 + al;
    return [b[0] / a0, b[1] / a0, b[2] / a0, -2 * c / a0, (1 - al) / a0];
  }
  class BeatDetector {
    constructor(o = {}) {
      this.rise = o.riseDb ?? 6; this.gate = o.gateDb ?? 12; this.minDb = o.minDb ?? -45;
      this.look = Math.max(1, Math.floor((o.lookMs ?? 80) / 10));
      this.refr = (o.refractoryMs ?? 120) / 1000;
      this.band = new Cascade([rbj('hp', 300, FS, 0.707), rbj('lp', 3400, FS, 0.707)]);
      this.hist = []; this.floor = null; this.t = 0; this.lastBeat = -1e9; this.level = -120;
      this.lastE = 0;                          // band energy of the last hop (for the gate)
    }
    hop(x) {                                   // x: 160 samples, -1..1 (beats.py: int16 / 32768)
      const y = this.band.run(Float64Array.from(x));
      let e = 0; for (let i = 0; i < y.length; i++) e += y[i] * y[i];
      e /= y.length; this.lastE = e;
      const db = e > 1e-12 ? 10 * Math.log10(e) : -120;
      this.t += 160 / FS;
      if (this.floor === null) this.floor = db;
      this.floor = db < this.floor ? db : this.floor + 0.03;
      this.level += (db > this.level ? 0.5 : 0.1) * (db - this.level);
      const ref = this.hist.length ? Math.min(...this.hist) : db;
      let beat = 0;
      if (db - ref >= this.rise && db >= this.floor + this.gate && db >= this.minDb &&
          this.t - this.lastBeat >= this.refr) { beat = 1; this.lastBeat = this.t; }
      this.hist.push(db); if (this.hist.length > this.look) this.hist.shift();
      return beat;
    }
  }

  class HapticChain {
    /* opts: gateDb (null/0 = gate off, default 12), gateRange (-40 dB), gateHold (60 ms), gateRelease (80 ms) */
    constructor(opts = {}) {
      this.gateDb = opts.gateDb === undefined ? 12 : opts.gateDb;
      this.range = opts.gateRange ?? -40; this.hold = (opts.gateHold ?? 60) / 1000;
      this.release = (opts.gateRelease ?? 80) / 1000;
      this.stone = new Cascade(STONE); this.aa = new Cascade(AA); this.beats = new BeatDetector();
      this.g = Math.pow(10, this.range / 20); this.floor = null; this.holdLeft = 0; this.open = false;
      this.openFrames = 0; this.frames = 0;
    }
    // _gate: ohm_lowlatency.py gate() with one 20 ms block
    _gate(y, lvl) {
      const n = y.length, dt = n / FS;
      if (!this.gateDb) { this.open = true; return; }
      let f = this.floor === null ? lvl : this.floor;
      if (lvl < f) f += (lvl - f) * Math.min(1, dt / 0.25);          // follow a quieter background
      else f = Math.min(lvl, f + (this.open ? 0.3 : 2.0) * dt);       // creep up slowly
      this.floor = f;
      if (lvl > f + this.gateDb) { this.open = true; this.holdLeft = this.hold; }
      else { this.holdLeft -= dt; if (this.holdLeft <= 0) this.open = false; }
      const rng = Math.pow(10, this.range / 20), g0 = this.g;
      const g1 = this.open ? 1 : Math.max(rng, g0 * Math.pow(10, this.range / 20 * dt / this.release));
      this.g = g1;
      for (let i = 0; i < n; i++) y[i] *= g0 + (g1 - g0) * (i + 1) / n;
    }
    process(frame) {                           // frame: 320 samples, -1..1
      let sq = 0; for (let i = 0; i < FRAME; i++) sq += frame[i] * frame[i];
      const levelDb = sq > 0 ? 10 * Math.log10(sq / FRAME) : -120;
      const b1 = this.beats.hop(frame.subarray(0, 160)), e1 = this.beats.lastE;
      const b2 = this.beats.hop(frame.subarray(160, 320)), e2 = this.beats.lastE;
      const bandDb = 10 * Math.log10((e1 + e2) / 2 + 1e-12);
      const y = this.stone.run(Float64Array.from(frame));
      this._gate(y, bandDb);
      this.aa.run(y);
      const out = new Int16Array(OUT);
      for (let j = 0; j < OUT; j++) {
        const v = Math.max(-1, Math.min(1, y[j * DECIM + DECIM - 1]));
        out[j] = Math.round(v < 0 ? v * 0x8000 : v * 0x7FFF);
      }
      this.frames++; if (this.open) this.openFrames++;
      return { samples: out, levelDb, speechDb: this.beats.level, beats: b1 + b2, gateOpen: this.open };
    }
  }

  const api = { HapticChain, BeatDetector, FS, FRAME, OUT, OUT_RATE: FS / DECIM, STONE, AA };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.HearthDSP = api;
})(typeof self !== 'undefined' ? self : this);

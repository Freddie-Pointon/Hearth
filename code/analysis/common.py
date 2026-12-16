"""analysis/common.py - shared helpers for every test.

Paths, test IDs, code version, capture save/load, per-capture metrics, the manifest,
JSON helpers and a standard burst plot. Metric definitions (used in every manifest):

METRICS v2 (18 Nov 2026, after T015). Changes from v1: every metric except clip_frac is
computed on a LOW-PASSED signal (causal 4th-order Butterworth, 15 kHz, identical on every
channel, so it delays all discs equally and the lags are unchanged). Reason: with gain 5.7
(C8) channel B carries ~6 mV rms of electrical noise around 31 kHz, far above the tap content;
it failed the 5 mV quiet check on every capture of T015 and raised B's onset threshold.
The onset threshold is now ONE value in mV shared by all discs in use (v1: 3 x each channel's
own noise or 20 % of its own peak, which favoured the quieter / stronger disc). Only the discs
in use count (--discs, stored as "- discs: AB" in info.md), so an empty channel can't be
"first". Re-scoring an older test with --replot replaces its v1 numbers with v2.

  discs              channels with a disc plugged in (default ABC)
  quiet window       the FIRST 3 ms of the burst (-10 to -7 ms before the trigger). T001 showed
                     slow taps start 3-6 ms before the 45 mV trigger fires, so a window that
                     ends just before the trigger is contaminated by the tap itself.
  baseline           mean of the raw quiet window
  noise_mV           std of the LOW-PASSED quiet window; noise_raw_mV: std of the raw one
  quality            "ok" if noise_mV < 5 mV on every disc in use and an onset was found;
                     otherwise "not_quiet" (something was already moving at the start of the
                     burst) or "no_onset". Analyses exclude captures whose quality is not "ok".
  peak_mV            max |low-passed x - baseline| after the quiet window
  early_mV           max |low-passed x - baseline| in the 1 ms after the first disc's onset
  clip_frac          fraction of RAW samples after the quiet window at the ADC rails (<=5 or >=4090)
  snr                peak_mV / noise_mV (linear)
  onset_us           first sample after the quiet window where the high-passed, low-passed
                     |x - baseline| exceeds the shared threshold for ONSET_RUN samples in a row:
                     max(ONSET_K x the largest high-passed quiet-window rms among the discs in use,
                     ONSET_MIN_MV). High-pass = subtract the mean of the previous 2 ms (causal):
                     removes the slow pre-tap hump found in T002. Time relative to the trigger
                     sample, skew-corrected (B +2 us, C +4 us). NaN for channels not in use.
  lag_XY_us          onset_Y - onset_X
  first_ch           disc in use with the earliest onset; strongest_ch: disc in use with the
                     largest peak_mV

ONSET v3 (12 Dec 2026, after T095-T098 on the MDF plank): onset_us is picked twice. First as above
(v2, kept as onset_v2_us_* and onset_thr_v2_mV). Then the shared threshold is raised to
max(v2 threshold, ONSET_REL x the largest high-passed |x| of the discs in use in a window from
ONSET_REL_PRE_MS before to ONSET_REL_POST_MS after the earliest v2 onset), and every disc is picked
again against that one threshold (same ONSET_RUN rule). Reason: on far pen taps (40-50 cm) a small
ripple (10-20 mV, 300-600 us ahead of the main arrival, on all discs at once) sat right at the v2
threshold and was caught on some discs but not others (T096 far_onsets.png). Plane-wave angle per
double tap, T098 (not used for tuning): far within +/-30 deg 65 % (v2) -> 100 % (v3), median
19 -> 5 deg; near 97 % -> 91 %, median 9 -> 12 deg. ONSET_REL = 0 gives v2 exactly.
Tests up to T098 were recorded with v2; --replot re-scores them with v3.
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import subprocess
from pathlib import Path

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

CODE_DIR = Path(__file__).resolve().parents[1]
ROOT = CODE_DIR.parent                       # C:\IoT
RESEARCH = ROOT / "research"
TESTS = RESEARCH                             # test folders sit directly in research\ (T###_name)
SETUPS = RESEARCH / "setups.md"
REGISTER = RESEARCH / "setup_register.json"     # used by get_config() and build_workbook.py
TAPS = "taps.csv"                            # per-test table (older tests: manifest.csv)

MV_PER_COUNT = 3300.0 / 4096.0
CHANNELS = ("A", "B", "C")
CLIP_LO, CLIP_HI = 5, 4090
QUIET_MS = 3.0           # quiet window = first 3 ms of the burst
NOISE_OK_MV = 5.0        # quiet-window noise above this on any channel -> quality "not_quiet"
EARLY_MS = 1.0           # early_mV window after the first onset
HP_MS = 2.0              # onset detection: subtract the average of the previous 2 ms (causal high-pass)
LP_HZ = 15000.0          # low-pass corner for all tap metrics (metrics v2): removes B's ~31 kHz noise
ONSET_K = 8.0            # shared onset threshold = ONSET_K x largest high-passed quiet rms of the discs in use
ONSET_MIN_MV = 3.0       # ... but never below this
ONSET_RUN = 3            # ... and exceeded for this many samples in a row (B has single-sample spikes ~5x rms)
ONSET_REL = 0.15         # onset v3: shared threshold >= this x the tap's largest early high-passed peak (0 = v2)
ONSET_REL_PRE_MS = 0.5   # ... peak window starts this long before the earliest v2 onset
ONSET_REL_POST_MS = 1.5  # ... and ends this long after it

SPEC_COLUMNS = (["capture_id", "timestamp", "block", "angle_deg", "dist_cm", "strength", "flag", "note"]
                + [f"peak_mV_{c}" for c in CHANNELS] + [f"clip_frac_{c}" for c in CHANNELS]
                + [f"noise_mV_{c}" for c in CHANNELS] + [f"snr_{c}" for c in CHANNELS]
                + [f"onset_us_{c}" for c in CHANNELS] + ["lag_AB_us", "lag_BC_us", "lag_CA_us"])
TAIL_COLUMNS = (["tags", "quality", "trigger_ch", "first_ch", "strongest_ch"]
                + [f"early_mV_{c}" for c in CHANNELS] + [f"noise_raw_mV_{c}" for c in CHANNELS]
                + ["onset_thr_mV", "fifo_overflow", "ring_overrun"])
TAG_TO_COLUMN = {"angle": "angle_deg", "dist": "dist_cm", "strength": "strength"}


# ---- IDs, versions, tags ------------------------------------------------------------
def _test_dirs():
    """Test folders in research/ plus any left in the old research/tests/ (IDs are never reused)."""
    for base in (RESEARCH, RESEARCH / "tests", RESEARCH / "_old" / "tests"):
        if base.exists():
            yield from (p for p in base.glob("T[0-9][0-9][0-9]_*") if p.is_dir())


def next_test_id() -> str:
    nums = [int(p.name[1:4]) for p in _test_dirs()]
    return f"T{(max(nums) + 1 if nums else 1):03d}"


def find_test_dir(test_id: str) -> Path:
    hits = sorted(p for p in _test_dirs() if p.name.upper().startswith(test_id.upper() + "_"))
    if not hits:
        raise FileNotFoundError(f"No folder for {test_id} in {RESEARCH}")
    return hits[0]


def code_version() -> str:
    if (CODE_DIR / ".git").exists():
        try:
            h = subprocess.run(["git", "-C", str(CODE_DIR), "rev-parse", "--short", "HEAD"],
                               capture_output=True, text=True, timeout=10).stdout.strip()
            dirty = subprocess.run(["git", "-C", str(CODE_DIR), "status", "--porcelain"],
                                   capture_output=True, text=True, timeout=10).stdout.strip()
            if h:
                return h + ("+dirty" if dirty else "")
        except Exception:
            pass
    sha = hashlib.sha1()
    for p in sorted(CODE_DIR.rglob("*.py")):
        if "__pycache__" in p.parts:
            continue
        sha.update(str(p.relative_to(CODE_DIR)).encode())
        sha.update(p.read_bytes())
    return "files-" + sha.hexdigest()[:10]


def parse_tags(text: str) -> dict:
    tags = {}
    for tok in text.split():
        if "=" in tok:
            k, v = tok.split("=", 1)
            tags[k.strip().lower()] = v.strip()
    return tags


# ---- JSON ---------------------------------------------------------------------------
def write_json(path: Path, obj) -> None:
    Path(path).write_text(json.dumps(_clean(obj), indent=2, ensure_ascii=False, default=_jsonable),
                          encoding="utf-8")


def _clean(o):
    """NaN/inf -> None (valid JSON), recursively."""
    if isinstance(o, dict):
        return {k: _clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_clean(v) for v in o]
    if isinstance(o, (float, np.floating)):
        return None if not np.isfinite(o) else round(float(o), 4)
    return o


def read_json(path: Path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _jsonable(o):
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return None if np.isnan(o) else round(float(o), 4)
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, Path):
        return str(o)
    raise TypeError(type(o))


def get_config(config_id: str) -> dict | None:
    if not REGISTER.exists():
        return None
    for c in read_json(REGISTER).get("configs", []):
        if c.get("id") == config_id:
            return c
    return None


# ---- captures -------------------------------------------------------------------------
def save_capture(path: Path, cap, capture_id: int) -> None:
    np.savez_compressed(
        path, adc=cap.adc, fs_per_channel=cap.fs_per_channel, skew_us=cap.skew_us,
        trigger_index=cap.trigger_index, trigger_channel=cap.trigger_channel,
        timestamp=cap.timestamp, capture_id=capture_id, threshold_mv=cap.threshold_mv,
        fifo_overflow=cap.fifo_overflow, ring_overrun=cap.ring_overrun,
        fs_measured_agg=cap.fs_measured_agg,
        armed_baseline_counts=np.array(cap.armed_baseline_counts))


def load_capture(path: Path) -> dict:
    with np.load(path) as z:
        d = {k: z[k] for k in z.files}
    for k in ("fs_per_channel", "skew_us", "threshold_mv", "fs_measured_agg"):
        d[k] = float(d[k])
    for k in ("trigger_index", "trigger_channel", "capture_id"):
        d[k] = int(d[k])
    d["timestamp"] = str(d["timestamp"])
    return d


def median5(x: np.ndarray) -> np.ndarray:
    m = np.median(sliding_window_view(x, 5, axis=-1), axis=-1)
    return np.pad(m, [(0, 0)] * (x.ndim - 1) + [(2, 2)], mode="edge")


def highpass(x: np.ndarray, fs: float) -> np.ndarray:
    """Causal high-pass: x[n] minus the mean of the previous HP_MS of samples (no look-ahead,
    so it can never make a tap appear to start early). Removes slow movement - the pre-tap
    hump, desk rocking, mains hum - while keeping the fast rise at the start of a tap."""
    w = max(int(HP_MS * 1e-3 * fs), 1)
    n = x.shape[-1]
    p = np.pad(x, [(0, 0)] * (x.ndim - 1) + [(w, 0)], mode="edge")
    s = np.concatenate([np.zeros(x.shape[:-1] + (1,)), np.cumsum(p, axis=-1)], axis=-1)
    return x - (s[..., w:w + n] - s[..., :n]) / w


def _lp_biquad(fc: float, fs: float, q: float):
    """RBJ-cookbook low-pass biquad, normalised (b0, b1, b2, a1, a2)."""
    w0 = 2 * np.pi * fc / fs
    c, al = np.cos(w0), np.sin(w0) / (2 * q)
    a0 = 1 + al
    return ((1 - c) / 2 / a0, (1 - c) / a0, (1 - c) / 2 / a0, -2 * c / a0, (1 - al) / a0)


def lowpass(x: np.ndarray, fs: float, fc: float = LP_HZ) -> np.ndarray:
    """Causal 4th-order Butterworth low-pass (two biquads, Q 0.541 and 1.307), run identically on
    every channel, so every disc gets the same delay and lags are unchanged. Starts in steady
    state at the mean of the first 50 samples (starting at the first sample alone let one noisy
    sample ring through the quiet window and inflate the onset threshold)."""
    x = np.asarray(x, dtype=np.float64)
    flat = x.reshape(-1, x.shape[-1])
    out = np.empty_like(flat)
    for ch in range(flat.shape[0]):
        sig = flat[ch].tolist()
        start = float(np.mean(flat[ch, :50]))
        for q in (0.5412, 1.3066):
            b0, b1, b2, a1, a2 = _lp_biquad(fc, fs, q)
            x1 = x2 = y1 = y2 = start
            res = []
            for xn in sig:
                yn = b0 * xn + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2
                res.append(yn)
                x2, x1, y2, y1 = x1, xn, y1, yn
            sig = res
        out[ch] = sig
    return out.reshape(x.shape)


def disc_indices(discs="ABC") -> tuple[int, ...]:
    """'AB' -> (0, 1). Anything empty or invalid -> all three channels."""
    s = "".join(c for c in str(discs or "").upper() if c in CHANNELS) or "ABC"
    return tuple(i for i, c in enumerate(CHANNELS) if c in s)


def test_discs(test_dir: Path) -> str:
    """Discs in use for a test, read from info.md ('- discs: AB' or double mode's
    'discs used: AB'). Default ABC."""
    p = Path(test_dir) / "info.md"
    if p.exists():
        m = re.search(r"discs(?: used)?:\s*([ABC]+)", p.read_text(encoding="utf-8"))
        if m:
            return m.group(1)
    return "ABC"


def set_test_discs(test_dir: Path, discs: str) -> None:
    """Write or replace the '- discs: AB' line in a test's info.md (settings part)."""
    p = Path(test_dir) / "info.md"
    s = "".join(c for c in str(discs or "").upper() if c in CHANNELS)
    if not p.exists() or not s:
        return
    t = p.read_text(encoding="utf-8")
    line = f"- discs: {s}"
    if re.search(r"^- discs: [ABC]+$", t, flags=re.M):
        t = re.sub(r"^- discs: [ABC]+$", line, t, flags=re.M)
    else:
        head, sep, rest = t.partition("## Summary")
        t = head.rstrip() + "\n" + line + "\n" + ("\n" + sep + rest if sep else "")
    p.write_text(t, encoding="utf-8")


def _first_runs(hp: np.ndarray, use, thr: float, start: int) -> np.ndarray:
    """Per disc: index of the first sample from `start` where hp > thr for ONSET_RUN samples in a row
    (-1 if none). Channels not in `use` stay -1."""
    out = np.full(hp.shape[0], -1)
    for ch in use:
        a = hp[ch, start:] > thr
        run = a[:len(a) - ONSET_RUN + 1].copy()
        for k in range(1, ONSET_RUN):
            run &= a[k:len(a) - ONSET_RUN + 1 + k]
        idx = np.flatnonzero(run)
        if idx.size:
            out[ch] = idx[0] + start
    return out


def capture_metrics(adc: np.ndarray, fs: float, skew_us: float, ti: int, discs="ABC",
                    onset_rel: float | None = None) -> dict:
    use = list(disc_indices(discs))
    mv = adc.astype(np.float64) * MV_PER_COUNT
    q_end = int(QUIET_MS * 1e-3 * fs)
    base = mv[:, :q_end].mean(axis=1)
    raw = mv - base[:, None]
    noise_raw = raw[:, :q_end].std(axis=1)
    dev = lowpass(raw, fs)                                   # metrics v2: tap band only
    noise = dev[:, :q_end].std(axis=1)
    peak = np.abs(dev[:, q_end:]).max(axis=1)
    clip = ((adc[:, q_end:] <= CLIP_LO) | (adc[:, q_end:] >= CLIP_HI)).mean(axis=1)
    snr = peak / np.maximum(noise, 1e-9)
    hp = np.abs(highpass(dev, fs))
    hp_rms = np.sqrt(np.mean(hp[:, :q_end] ** 2, axis=1))
    # ONE threshold for every disc in use, so neither a quieter nor a stronger disc is favoured
    thr = max(ONSET_K * float(hp_rms[use].max()), ONSET_MIN_MV)
    to_us = lambda idx: np.array([(i - ti) / fs * 1e6 + ch * skew_us if i >= 0 else np.nan
                                  for ch, i in enumerate(idx)])
    idx_v2 = _first_runs(hp, use, thr, q_end)                   # v2 pick
    onset_v2 = to_us(idx_v2)
    rel = ONSET_REL if onset_rel is None else onset_rel
    thr_v2, onset_idx = thr, idx_v2
    if rel > 0 and (idx_v2 >= 0).any():                          # v3: raise the shared threshold
        i0 = int(idx_v2[idx_v2 >= 0].min())
        a = max(i0 - int(ONSET_REL_PRE_MS * 1e-3 * fs), q_end)
        b = i0 + int(ONSET_REL_POST_MS * 1e-3 * fs)
        thr = max(thr_v2, rel * float(hp[use, a:b].max()))
        onset_idx = _first_runs(hp, use, thr, q_end)
    onset = to_us(onset_idx)
    early = np.full(3, np.nan)
    if (onset_idx >= 0).any():
        i0 = int(onset_idx[onset_idx >= 0].min())
        early = np.abs(dev[:, i0: i0 + int(EARLY_MS * 1e-3 * fs)]).max(axis=1)
    if np.any(noise[use] >= NOISE_OK_MV):
        quality = "not_quiet"
    elif not np.isfinite(onset).any():
        quality = "no_onset"
    else:
        quality = "ok"
    m = {}
    for i, c in enumerate(CHANNELS):
        m[f"peak_mV_{c}"] = round(peak[i], 2)
        m[f"clip_frac_{c}"] = round(clip[i], 5)
        m[f"noise_mV_{c}"] = round(noise[i], 3)
        m[f"noise_raw_mV_{c}"] = round(noise_raw[i], 3)
        m[f"snr_{c}"] = round(snr[i], 2)
        m[f"onset_us_{c}"] = round(onset[i], 1)
        m[f"early_mV_{c}"] = round(early[i], 2)
        m[f"onset_v2_us_{c}"] = round(onset_v2[i], 1)
    m["onset_thr_mV"] = round(thr, 2)
    m["onset_thr_v2_mV"] = round(thr_v2, 2)
    m["lag_AB_us"] = round(onset[1] - onset[0], 1)
    m["lag_BC_us"] = round(onset[2] - onset[1], 1)
    m["lag_CA_us"] = round(onset[0] - onset[2], 1)
    m["first_ch"] = CHANNELS[int(np.nanargmin(onset))] if np.isfinite(onset).any() else ""
    m["strongest_ch"] = CHANNELS[use[int(np.argmax(peak[use]))]]
    m["quality"] = quality
    return m


def newest_config() -> str:
    """Last '## C#' heading in research/setups.md (the setup currently on the desk)."""
    if SETUPS.exists():
        ids = re.findall(r"^##\s+(C\d+)", SETUPS.read_text(encoding="utf-8"), flags=re.M)
        if ids:
            return ids[-1]
    return "C?"


def taps_path(test_dir: Path) -> Path:
    p = Path(test_dir) / TAPS
    old = Path(test_dir) / "manifest.csv"
    return old if (not p.exists() and old.exists()) else p


def recompute_manifest(test_dir: Path, extra_columns=(), discs=None) -> list[dict]:
    """Recompute every capture's metrics from its raw .npz with the CURRENT definitions and
    rewrite the taps table. User fields (flag, note, block, tags and tag columns) are kept.
    discs: channels in use; default = the '- discs:' line in info.md, else ABC."""
    test_dir = Path(test_dir)
    discs = discs or test_discs(test_dir)
    path = taps_path(test_dir)
    old = read_manifest(path)
    man = Manifest(path, extra_columns)
    for r in old:
        cap = load_capture(test_dir / "data" / f"cap_{int(r['capture_id']):04d}.npz")
        m = capture_metrics(cap["adc"], cap["fs_per_channel"], cap["skew_us"], cap["trigger_index"],
                            discs=discs)
        man.rows.append({c: (m[c] if c in m else r.get(c, "")) for c in man.columns})
    man.save()
    return man.rows


# ---- manifest -------------------------------------------------------------------------
class Manifest:
    """manifest.csv, rewritten in full on every change (small file, always consistent)."""

    def __init__(self, path: Path, extra_columns=()):
        self.path = Path(path)
        self.columns = SPEC_COLUMNS + list(extra_columns) + TAIL_COLUMNS
        self.rows: list[dict] = []

    def add(self, row: dict) -> None:
        self.rows.append({c: row.get(c, "") for c in self.columns})
        self.save()

    def update_last(self, **kw) -> dict | None:
        if not self.rows:
            return None
        self.rows[-1].update(kw)
        self.save()
        return self.rows[-1]

    def update(self, capture_id: int, **kw) -> dict | None:
        for r in self.rows:
            if str(r["capture_id"]) == str(capture_id):
                r.update(kw)
                self.save()
                return r
        return None

    def save(self) -> None:
        with open(self.path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=self.columns)
            w.writeheader()
            w.writerows(self.rows)


def read_manifest(path: Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def fnum(x) -> float:
    try:
        return float(x)
    except (TypeError, ValueError):
        return float("nan")


# ---- plotting ---------------------------------------------------------------------------
def plot_burst(ax, cap: dict, t0_ms=-2.0, t1_ms=15.0, title=None, legend=True):
    import plotstyle
    mv = cap["adc"].astype(np.float64) * MV_PER_COUNT
    fs, ti = cap["fs_per_channel"], cap["trigger_index"]
    n = mv.shape[1]
    for ch, c in enumerate(CHANNELS):
        t = (np.arange(n) - ti) / fs * 1e3 + ch * cap["skew_us"] / 1e3
        sel = (t >= t0_ms) & (t <= t1_ms)
        ax.plot(t[sel], mv[ch, sel], lw=0.8, color=plotstyle.CHANNEL_COLORS[c], label=c)
    ax.axvline(0, color=plotstyle.SLATE, lw=0.6, ls="--")
    ax.set(xlabel="time from trigger (ms)", ylabel="mV")
    if title:
        ax.set_title(title)
    if legend:
        ax.legend(loc="upper right")
    ax.grid(True)

"""picolink.py - laptop side of the Double Tap burst-capture link.

    find_port()        find the Pico by USB vendor ID 2e8a (the COM port is never hard-coded)
    upload_firmware()  copy pico/capture.py to the Pico with mpremote
    PicoLink           start capture.run() on the Pico through the raw REPL, then:
                       ping(), configure(), arm(), wait_capture(), close()
    Capture            one burst: adc (3, N) uint16 rows A, B, C + metadata
    DoubleCapture      double-tap mode: tap1 / tap2 Capture snapshots + 1 ms envelope
                       (configure_double(), arm_double(), wait_double())
    led(), snap()      cap-1.5: LED ring commands; raw untriggered 60 ms ring (noise tests)

Used by check_pico.py (smoke test) and run_test.py.
"""
from __future__ import annotations

import subprocess
import sys
import time
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import numpy as np
import serial
from serial.tools import list_ports

CODE_DIR = Path(__file__).resolve().parent
FIRMWARE = CODE_DIR / "pico" / "capture.py"
PICO_VID = 0x2E8A
MV_PER_COUNT = 3300.0 / 4096.0
CHANNELS = ("A", "B", "C")


class PicoError(RuntimeError):
    pass


# ---------------------------------------------------------------------------------
def find_port() -> str:
    ports = [p for p in list_ports.comports() if p.vid == PICO_VID]
    if not ports:
        raise PicoError("No Pico found (USB vendor ID 2e8a). Check the USB cable.")
    if len(ports) > 1:
        print(f"[picolink] {len(ports)} Picos found, using {ports[0].device}")
    return ports[0].device


def compile_mpy(src: Path = FIRMWARE) -> Path | None:
    """Compile the firmware to .mpy on the laptop (cap-1.7a, 6 Dec 2026). Compiling the 45 KB source
    on the Pico fragmented its heap so the double-tap buffers no longer fitted (T068). Returns the
    .mpy path, or None if mpy-cross is not installed (py -m pip install mpy-cross)."""
    try:
        import mpy_cross
    except ImportError:
        return None
    out = src.with_suffix(".mpy")
    p = mpy_cross.run("-march=armv6m", "-o", str(out), str(src),
                      stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    o, e = p.communicate(timeout=60)
    if p.returncode != 0:
        raise PicoError("mpy-cross failed:\n" + (o + e).decode(errors="replace"))
    return out


def _mpremote(port: str, *args: str, timeout: float = 60) -> subprocess.CompletedProcess:
    cmd = [sys.executable, "-m", "mpremote", "connect", port, *args]
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        raise PicoError("mpremote timed out while uploading the firmware.")


def upload_firmware(port: str, src: Path = FIRMWARE) -> None:
    mpy = compile_mpy(src)
    if mpy is not None:
        # .py is found before .mpy on import, so the old source must go from the Pico
        _mpremote(port, "fs", "rm", ":capture.py")          # fails harmlessly if it isn't there
        r = _mpremote(port, "fs", "cp", str(mpy), ":capture.mpy")
    else:
        print("[picolink] mpy-cross not installed - uploading the source (py -m pip install mpy-cross)")
        _mpremote(port, "fs", "rm", ":capture.mpy")
        r = _mpremote(port, "fs", "cp", str(src), ":capture.py")
    if r.returncode != 0:
        msg = (r.stdout + r.stderr).strip()
        raise PicoError(f"Firmware upload failed:\n{msg}\n"
                        "If the port is busy: close Thonny, disconnect any VS Code Pico extension\n"
                        "(MicroPico status bar / 'MicroPico: Disconnect'), stop stray python processes, retry.")


# ---------------------------------------------------------------------------------
@dataclass
class Capture:
    adc: np.ndarray                 # (3, N) uint16, rows A, B, C
    trigger_index: int              # per-channel sample index of the trigger crossing
    trigger_channel: int            # channel (0=A,1=B,2=C) whose sample crossed first
    fs_per_channel: float           # Hz
    skew_us: float                  # B lags A by skew, C lags A by 2*skew
    timestamp: str                  # laptop local time when the burst arrived
    pico_ticks_us: int
    fifo_overflow: bool             # ADC FIFO overflowed -> channel order may be broken
    ring_overrun: bool              # pre-trigger samples were overwritten
    armed_baseline_counts: tuple    # per-channel baseline the trigger used
    fs_measured_agg: float          # aggregate rate measured on the Pico (samples / elapsed)
    threshold_mv: float

    def mv(self) -> np.ndarray:
        return self.adc.astype(np.float64) * MV_PER_COUNT


@dataclass
class DoubleCapture:
    tap1: Capture                   # full-speed snapshot around tap 1
    tap2: Capture | None            # full-speed snapshot around tap 2 (None = no tap 2 in the gap)
    env_counts: np.ndarray          # (3, nb) uint16: max |x - baseline| per 1 ms block, rows A, B, C
    env_t_ms: np.ndarray            # (nb,) start of each block, ms from the tap-1 crossing
    gap_ms: float                   # tap-2 crossing minus tap-1 crossing (nan = no tap 2)
    rearm_ms: float                 # when the ringing died (every disc below the re-arm level for quiet_ms),
                                    # ms after tap 1 (nan = never); report only since cap-1.2
    settings: dict                  # CFG + DCFG used
    env_hp_counts: np.ndarray | None = None   # (3, nb) max |fast rise| per 1 ms block (cap-1.3+), counts
    max_lag_ms: float = float("nan")          # how far behind the Pico's processing got (cap-1.4+);
                                              # data is overwritten (overrun) beyond 51 ms

    @property
    def is_double(self) -> bool:
        return self.tap2 is not None

    def env_mv(self) -> np.ndarray:
        return self.env_counts.astype(np.float64) * MV_PER_COUNT


# ---------------------------------------------------------------------------------
class PicoLink:
    def __init__(self, port: str | None = None, upload: bool = True, verbose: bool = True):
        self.port = port or find_port()
        self.verbose = verbose
        self._buf = b""
        self._armed_base = (float("nan"),) * 3
        self.cfg: dict = {}
        if upload:
            self._log(f"uploading {FIRMWARE.name} to {self.port} ...")
            upload_firmware(self.port)
        self.ser = self._open()
        self.banner = self._start()
        self._log(self.banner)

    # -- plumbing -------------------------------------------------------------------
    def _log(self, msg):
        if self.verbose:
            print(f"[picolink] {msg}")

    def _open(self):
        last = None
        for _ in range(40):
            try:
                return serial.Serial(self.port, 115200, timeout=0.05, write_timeout=2)
            except serial.SerialException as e:
                last = e
                time.sleep(0.1)
        raise PicoError(f"Could not open {self.port}: {last}\n"
                        "Is Thonny, a VS Code Pico extension or another serial monitor holding it? Close it and retry.")

    def _read_some(self):
        chunk = self.ser.read(self.ser.in_waiting or 1)
        if chunk:
            self._buf += chunk
        return bool(chunk)

    def _read_until(self, marker: bytes, timeout: float, what: str) -> bytes:
        deadline = time.monotonic() + timeout
        while marker not in self._buf:
            if not self._read_some() and time.monotonic() > deadline:
                raise PicoError(f"Timeout while {what}. Pico said:\n"
                                + self._buf.decode(errors="replace"))
        before, _, self._buf = self._buf.partition(marker)
        return before

    def _rest_text(self, wait=0.5) -> str:
        deadline = time.monotonic() + wait
        while time.monotonic() < deadline:
            self._read_some()
        text = self._buf.decode(errors="replace").replace("\x04", "\n")
        self._buf = b""
        return text

    def readline(self, timeout: float | None = None) -> str:
        deadline = None if timeout is None else time.monotonic() + timeout
        while b"\n" not in self._buf:
            if not self._read_some() and deadline is not None and time.monotonic() > deadline:
                raise TimeoutError
        line, _, self._buf = self._buf.partition(b"\n")
        text = line.decode(errors="replace").replace("\x04", "").strip()
        if text.startswith("Traceback"):
            raise PicoError("Pico raised an exception:\n" + text + "\n" + self._rest_text())
        return text

    def read_exact(self, n: int, timeout: float) -> bytes:
        deadline = time.monotonic() + timeout
        while len(self._buf) < n:
            if not self._read_some() and time.monotonic() > deadline:
                raise PicoError(f"Timeout: got {len(self._buf)} of {n} data bytes")
        data, self._buf = self._buf[:n], self._buf[n:]
        return data

    def send(self, line: str):
        self.ser.write((line + "\n").encode())

    def _expect(self, word: str, timeout: float) -> str:
        try:
            line = self.readline(timeout)
        except TimeoutError:
            raise PicoError(f"Timeout waiting for {word}")
        if line.startswith("ERR"):
            raise PicoError(line)
        if not line.startswith(word):
            raise PicoError(f"Expected {word}, got {line!r}")
        return line

    def _start(self) -> str:
        s = self.ser
        s.write(b"\r\x03\x03")                 # interrupt whatever is running
        time.sleep(0.3)
        s.reset_input_buffer()
        self._buf = b""
        s.write(b"\r\x01")                     # raw REPL
        self._read_until(b"raw REPL; CTRL-B to exit\r\n>", 3.0, "entering raw REPL")
        s.write(b"import sys\nsys.modules.pop('capture', None)\nimport capture\ncapture.run()\n\x04")
        self._read_until(b"OK", 3.0, "starting capture.run()")
        try:
            line = self.readline(5.0)
        except TimeoutError:
            raise PicoError("No READY from capture.run(). Pico said:\n" + self._rest_text())
        if not line.startswith("READY"):
            raise PicoError(f"Unexpected start-up output: {line}\n{self._rest_text()}")
        return line

    # -- commands -------------------------------------------------------------------
    def ping(self) -> str:
        self.send("PING")
        return self._expect("PONG", 2.0)

    def diag(self, ms: int = 5000, on_line=print) -> list[str]:
        """Run the firmware's DIAG mode (no trigger); each report line is passed to
        on_line as it arrives (so a lock-up still shows how far it got)."""
        self.send(f"DIAG {ms}")
        lines = []
        while True:
            try:
                line = self.readline(3.0)
            except TimeoutError:
                raise PicoError("DIAG stopped reporting (no line for 3 s) - the Pico has "
                                "probably locked up. Unplug/replug it before the next run.")
            if line.startswith("ERR"):
                raise PicoError(line)
            lines.append(line)
            on_line("   " + line)
            if line == "DIAG done":
                return lines

    def led(self, *args) -> str:
        """LED ring (cap-1.5): led("OFF"), led("ARC", deg, bright), led("FULL", bright),
        led("SWEEP", deg_a, deg_b, leg_ms, bright)."""
        self.send("LED " + " ".join(str(a) for a in args))
        return self._expect("LED", 2.0)

    def snap(self) -> tuple[np.ndarray, dict]:
        """Raw untriggered 60 ms of all three channels (cap-1.5 SNAP).
        Returns adc (3, N) uint16 rows A, B, C in time order, plus metadata."""
        self.send("SNAP")
        p = self._expect("SNAP", 3.0).split()
        n, w, over, cks, elapsed = (int(x) for x in p[1:6])
        raw = self.read_exact(2 * n, 10.0)
        try:
            end = self.readline(2.0)
        except TimeoutError:
            end = "<timeout>"
        if end != "END":
            raise PicoError(f"SNAP not terminated by END (got {end!r}) - stream out of sync")
        data = np.frombuffer(raw, dtype="<u2")
        if int(data.astype(np.int64).sum()) != cks:
            raise PicoError("Checksum mismatch - SNAP corrupted on USB")
        order = (w + np.arange(n)) % n              # oldest sample first
        chan = order % 3                            # ring index i holds channel i % 3
        start = int(np.argmax(chan == 0))
        m = (n - start) // 3 * 3
        adc = data[order][start:start + m].reshape(-1, 3).T.copy()
        fs_agg = self.cfg.get("fs_agg", 500000.0)
        return adc, dict(fs_per_channel=fs_agg / 3.0, fifo_overflow=bool(over), elapsed_us=elapsed,
                         timestamp=datetime.now().isoformat(timespec="milliseconds"))

    def configure(self, pre_ms=10, post_ms=40, thr_mv=80) -> dict:
        self.send(f"CFG {pre_ms} {post_ms} {thr_mv}")
        p = self._expect("CFG", 2.0).split()
        self.cfg = dict(pre_ms=float(p[1]), post_ms=float(p[2]), thr_mv=float(p[3]),
                        fs_agg=float(p[4]), ring=int(p[5]))
        return self.cfg

    def arm(self) -> tuple:
        if not self.cfg:
            self.send("GET")
            p = self._expect("CFG", 2.0).split()
            self.cfg = dict(pre_ms=float(p[1]), post_ms=float(p[2]), thr_mv=float(p[3]),
                            fs_agg=float(p[4]), ring=int(p[5]))
        self.send("ARM")
        p = self._expect("ARMED", 2.0).split()
        self._armed_base = tuple(float(x) for x in p[1:4])
        return self._armed_base

    # -- double-tap mode ------------------------------------------------------------
    def mem(self) -> tuple[int, int]:
        """(free, allocated) bytes on the Pico heap."""
        self.send("MEM")
        p = self._expect("MEM", 2.0).split()
        return int(p[1]), int(p[2])

    def configure_double(self, gap_ms=400, rearm_pct=50, env_ms=450, quiet_ms=5, min_gap_ms=100) -> dict:
        self.send(f"DCFG {gap_ms} {rearm_pct} {env_ms} {quiet_ms} {min_gap_ms}")
        p = self._expect("DCFG", 2.0).split()
        self.dcfg = dict(gap_ms=float(p[1]), rearm_pct=float(p[2]), env_ms=float(p[3]), quiet_ms=float(p[4]),
                         min_gap_ms=float(p[5]) if len(p) > 5 else 0.0)
        return self.dcfg

    def arm_double(self) -> tuple:
        self.send("DARM")
        p = self._expect("ARMED", 2.0).split()
        self._armed_base = tuple(float(x) for x in p[1:4])
        return self._armed_base

    def wait_double(self, cancel=None, timeout: float | None = None, keep_late: bool = False,
                    poll: float = 0.05) -> DoubleCapture | None:
        """Like wait_capture, for DARM. Returns None if cancelled before tap 1."""
        return self._wait("DCAP", cancel, timeout, keep_late, poll)

    def wait_capture(self, cancel=None, timeout: float | None = None) -> Capture | None:
        return self._wait("CAP", cancel, timeout)

    def _wait(self, word: str, cancel=None, timeout: float | None = None, keep_late: bool = False,
              poll: float = 0.05):
        """Block until a burst arrives. cancel() is polled; if it returns True (or the
        timeout passes) the capture is cancelled and None is returned.
        keep_late (13 Dec 2026, Hearth voice glow): if a tap had already started when the cancel
        went out, the Pico still sends the burst (it ignores a late cancel) - return it instead of
        dropping it. poll = how often cancel() is checked while nothing arrives (s)."""
        t0 = time.monotonic()
        cancelled_at = None
        while True:
            try:
                line = self.readline(poll)
            except TimeoutError:
                if cancelled_at is None:
                    if (cancel and cancel()) or (timeout and time.monotonic() - t0 > timeout):
                        self.send("C")
                        cancelled_at = time.monotonic()
                elif time.monotonic() - cancelled_at > 3:
                    raise PicoError("Pico did not acknowledge the cancel")
                continue
            if line == "CANCELLED":
                return None
            if line.startswith("ERR"):
                raise PicoError(line)
            if line.startswith(word + " "):
                cap = self._read_capture(line) if word == "CAP" else self._read_double(line)
                return None if (cancelled_at is not None and not keep_late) else cap
            if line:
                self._log(f"(pico) {line}")

    def _read_capture(self, header: str) -> Capture:
        n, trig, t_us, over, overrun, cks, total, elapsed = (int(x) for x in header.split()[1:9])
        raw = self.read_exact(2 * n, 10.0)
        try:
            end = self.readline(2.0)
        except TimeoutError:
            end = "<timeout>"
        if end != "END":
            raise PicoError(f"Burst not terminated by END (got {end!r}) - stream out of sync")
        data = np.frombuffer(raw, dtype="<u2")
        if int(data.astype(np.int64).sum()) != cks:
            raise PicoError("Checksum mismatch - burst corrupted on USB")
        fs_agg = self.cfg.get("fs_agg", 500000.0)
        return Capture(
            adc=data.reshape(-1, 3).T.copy(),
            trigger_index=trig // 3,
            trigger_channel=trig % 3,
            fs_per_channel=fs_agg / 3.0,
            skew_us=1e6 / fs_agg,
            timestamp=datetime.now().isoformat(timespec="milliseconds"),
            pico_ticks_us=t_us,
            fifo_overflow=bool(over),
            ring_overrun=bool(overrun),
            armed_baseline_counts=self._armed_base,
            fs_measured_agg=(total / elapsed * 1e6) if elapsed > 0 else float("nan"),
            threshold_mv=self.cfg.get("thr_mv", float("nan")),
        )

    def _read_double(self, header: str) -> DoubleCapture:
        f = [int(x) for x in header.split()[1:]]
        n, trig1, trig2, gap, rearm, nb, over, overrun, cks1, cks2, cke, total, elapsed = f[:13]
        per = f[13] if len(f) > 13 else 3              # envelope values per block (6 from cap-1.3)
        max_lag = f[14] if len(f) > 14 else -1         # cap-1.4+
        raw1 = self.read_exact(2 * n, 10.0)
        raw2 = self.read_exact(2 * n, 10.0) if trig2 >= 0 else b""
        rawe = self.read_exact(2 * per * nb, 10.0)
        try:
            end = self.readline(2.0)
        except TimeoutError:
            end = "<timeout>"
        if end != "END":
            raise PicoError(f"Double capture not terminated by END (got {end!r}) - stream out of sync")
        d1 = np.frombuffer(raw1, dtype="<u2")
        d2 = np.frombuffer(raw2, dtype="<u2")
        de = np.frombuffer(rawe, dtype="<u2")
        if (int(d1.astype(np.int64).sum()) != cks1 or int(d2.astype(np.int64).sum()) != cks2
                or int(de.astype(np.int64).sum()) != cke):
            raise PicoError("Checksum mismatch - double capture corrupted on USB")
        fs_agg = self.cfg.get("fs_agg", 500000.0)
        stamp = datetime.now().isoformat(timespec="milliseconds")

        def cap(data, trig):
            return Capture(adc=data.reshape(-1, 3).T.copy(), trigger_index=trig // 3, trigger_channel=trig % 3,
                           fs_per_channel=fs_agg / 3.0, skew_us=1e6 / fs_agg, timestamp=stamp, pico_ticks_us=0,
                           fifo_overflow=bool(over), ring_overrun=bool(overrun),
                           armed_baseline_counts=self._armed_base,
                           fs_measured_agg=(total / elapsed * 1e6) if elapsed > 0 else float("nan"),
                           threshold_mv=self.cfg.get("thr_mv", float("nan")))

        block = 500.0                                   # interleaved samples per envelope block (firmware ENV_BLOCK)
        env_t_ms = (np.arange(nb) * block - trig1) / fs_agg * 1e3
        env_all = de.reshape(-1, per).T.copy()
        return DoubleCapture(
            tap1=cap(d1, trig1),
            tap2=cap(d2, trig2) if trig2 >= 0 else None,
            env_counts=env_all[:3],
            env_t_ms=env_t_ms,
            gap_ms=gap / fs_agg * 1e3 if gap >= 0 else float("nan"),
            rearm_ms=rearm / fs_agg * 1e3 if rearm >= 0 else float("nan"),
            settings={**self.cfg, **getattr(self, "dcfg", {})},
            env_hp_counts=env_all[3:6] if per >= 6 else None,
            max_lag_ms=max_lag / fs_agg * 1e3 if max_lag >= 0 else float("nan"),
        )

    def close(self):
        """Stop capture.run() and return the Pico to its normal REPL. Never raises:
        if the Pico has stopped responding it just closes the port."""
        try:
            self.send("Q")
            try:
                self._expect("BYE", 2.0)
            except Exception:
                pass
            time.sleep(0.1)
            self.ser.write(b"\x02")             # leave raw REPL -> normal REPL
        except serial.SerialException:
            print("[picolink] Pico not responding - unplug/replug it before the next run.")
        finally:
            try:
                self.ser.close()
            except Exception:
                pass

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()

"""check_pico.py - smoke test for the burst-capture chain (firmware + picolink).

    py C:\\IoT\\code\\check_pico.py            # 3 taps, plot at the end
    py C:\\IoT\\code\\check_pico.py --taps 5 --no-plot
    py C:\\IoT\\code\\check_pico.py --diag     # 5 s free-run, no trigger: is the DMA ring running?

Uploads pico/capture.py, starts it, captures a few taps and checks:
  * no ADC FIFO overflow, no ring overrun, checksum OK (checked in picolink)
  * aggregate sample rate measured on the Pico within 0.5 % of 500 kS/s
  * pre-trigger noise < 20 mV rms on every channel
  * the sample at the reported trigger index really exceeds the threshold
Then prints per-channel peak / noise / onset and plots the last burst.
Nothing is saved - this only checks the plumbing before run_test.py exists.
"""
import argparse
import sys

import numpy as np

from picolink import CHANNELS, PicoError, PicoLink
import plotstyle


def key_pressed() -> bool:
    try:
        import msvcrt
    except ImportError:
        return False
    if msvcrt.kbhit():
        msvcrt.getwch()
        return True
    return False


def summarise(cap):
    mv = cap.mv()
    ti = cap.trigger_index
    pre = mv[:, : max(ti - 30, 10)]                         # quiet part before the trigger
    base = pre.mean(axis=1)
    noise = pre.std(axis=1)
    dev = mv - base[:, None]
    peak = np.abs(dev).max(axis=1)
    t_peak_ms = (np.abs(dev).argmax(axis=1) - ti) / cap.fs_per_channel * 1e3
    onset_us = []
    for ch in range(3):
        thr = max(5 * noise[ch], 0.1 * peak[ch])
        idx = np.flatnonzero(np.abs(dev[ch, ti - 30:]) > thr)
        onset_us.append((idx[0] + ti - 30 - ti) / cap.fs_per_channel * 1e6 + ch * cap.skew_us
                        if idx.size else float("nan"))
    return base, noise, peak, t_peak_ms, np.array(onset_us)


def check(cap, noise):
    ok = True
    def line(cond, text):
        nonlocal ok
        ok &= bool(cond)
        print(f"   [{'PASS' if cond else 'FAIL'}] {text}")
    line(not cap.fifo_overflow, "no ADC FIFO overflow")
    line(not cap.ring_overrun, "no ring-buffer overrun")
    line(abs(cap.fs_measured_agg / 500e3 - 1) < 0.005,
         f"aggregate rate {cap.fs_measured_agg / 1e3:.2f} kS/s (target 500)")
    line(np.all(noise < 20), "pre-trigger noise < 20 mV rms on A, B, C")
    ch, ti = cap.trigger_channel, cap.trigger_index
    b = cap.armed_baseline_counts[ch]
    d_mv = abs(float(cap.adc[ch, ti]) - b) * 3300 / 4096
    line(d_mv > cap.threshold_mv,
         f"trigger sample on {CHANNELS[ch]} is {d_mv:.0f} mV from baseline (thr {cap.threshold_mv:.0f} mV)")
    return ok


def plot(cap):
    import matplotlib.pyplot as plt
    plotstyle.apply()
    mv = cap.mv()
    n = mv.shape[1]
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 7))
    for ch in range(3):
        col = plotstyle.CHANNEL_COLORS[CHANNELS[ch]]
        t_ms = (np.arange(n) - cap.trigger_index) / cap.fs_per_channel * 1e3 + ch * cap.skew_us / 1e3
        ax1.plot(t_ms, mv[ch], lw=0.8, color=col, label=CHANNELS[ch])
        sel = np.abs(t_ms) < 1.0
        ax2.plot(t_ms[sel] * 1e3, mv[ch, sel], ".-", ms=3, lw=0.8, color=col, label=CHANNELS[ch])
    ax1.axvline(0, color=plotstyle.SLATE, lw=0.6, ls="--")
    ax1.set(xlabel="time from trigger (ms)", ylabel="mV", title=f"Burst {cap.timestamp}")
    ax2.axvline(0, color=plotstyle.SLATE, lw=0.6, ls="--")
    ax2.set(xlabel="time from trigger (µs), skew-corrected", ylabel="mV", title="±1 ms around trigger")
    for ax in (ax1, ax2):
        ax.legend()
        ax.grid(alpha=0.3)
    fig.tight_layout()
    plt.show()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--taps", type=int, default=3)
    ap.add_argument("--thr", type=float, default=80, help="trigger threshold, mV from baseline")
    ap.add_argument("--no-plot", action="store_true")
    ap.add_argument("--diag", action="store_true", help="free-run diagnostic, tap during it")
    ap.add_argument("--secs", type=float, default=5, help="DIAG duration in seconds")
    args = ap.parse_args()

    if args.diag:
        try:
            with PicoLink() as pico:
                print(f"\nDIAG: running {args.secs:g} s with no trigger. One row = max deviation "
                      "per channel in a 250 ms window.")
                pico.diag(int(args.secs * 1000))
        except PicoError as e:
            print(f"\nERROR: {e}")
            sys.exit(1)
        return

    all_ok = True
    last = None
    try:
        with PicoLink() as pico:
            print(f"   {pico.ping()}")
            print(f"   {pico.configure(10, 40, args.thr)}")
            for i in range(args.taps):
                base = pico.arm()
                where = CHANNELS[i % 3]
                print(f"\nTap {i + 1}/{args.taps}: ARMED (baselines "
                      + ", ".join(f"{c} {b * 3300 / 4096:.0f} mV" for c, b in zip(CHANNELS, base))
                      + f").\n   -> Tap ONCE, firmly, ~3 cm outside disc {where}, then wait for the results."
                      + "\n      (only the first tap is captured; any key = cancel, 20 s timeout)")
                cap = pico.wait_capture(cancel=key_pressed, timeout=20)
                if cap is None:
                    print("   no capture (cancelled or timed out) - tap harder or lower --thr")
                    continue
                last = cap
                base, noise, peak, t_peak, onset = summarise(cap)
                print(f"   burst {cap.adc.shape}, trigger idx {cap.trigger_index} "
                      f"on {CHANNELS[cap.trigger_channel]}")
                print("   ch   base mV  noise mV  peak mV  t_peak ms  onset us")
                for ch in range(3):
                    print(f"   {CHANNELS[ch]}   {base[ch]:7.0f}  {noise[ch]:8.1f}  {peak[ch]:7.0f}"
                          f"  {t_peak[ch]:9.2f}  {onset[ch]:8.1f}")
                strongest = CHANNELS[int(np.argmax(peak))]
                print(f"   strongest channel: {strongest} (you tapped beside {where})"
                      + ("" if strongest == where else "   <-- MISMATCH"))
                all_ok &= check(cap, noise)
    except PicoError as e:
        print(f"\nERROR: {e}")
        sys.exit(1)

    print("\nOVERALL:", "PASS" if all_ok and last is not None else "CHECK OUTPUT ABOVE")
    if last is not None and not args.no_plot:
        plot(last)


if __name__ == "__main__":
    main()

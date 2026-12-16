"""led_calibrate.py - light the LED ring one LED at a time, to find which LED points at
0 deg (disc A) and which way the numbering runs.

    py C:\\IoT\\code\\led_calibrate.py [--bright 60] [--no-upload]

A window with one button per LED (0 = first LED after DIN). Click a number to light only
that LED. Left / Right arrow keys (or the < > buttons) step to the previous / next LED.
Closing the window turns the ring off. Thonny must be closed (it holds the port).
"""
from __future__ import annotations

import argparse
import sys
import tkinter as tk
from pathlib import Path

CODE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(CODE_DIR))

from picolink import PicoError, PicoLink     # noqa: E402
import plotstyle as ps                       # noqa: E402

N = 24


def main():
    ap = argparse.ArgumentParser(description="Light one LED at a time.", usage=__doc__)
    ap.add_argument("--bright", type=float, default=60, help="0-255, firmware cap 80 (default 60)")
    ap.add_argument("--no-upload", action="store_true", help="skip the firmware upload")
    args = ap.parse_args()
    try:
        pico = PicoLink(upload=not args.no_upload)
    except PicoError as e:
        sys.exit(f"ERROR: {e}")

    root = tk.Tk()
    root.title("LED ring - find 0 deg (disc A)")
    status = tk.StringVar(value="Click an LED number. Arrow keys step left / right.")
    cur = {"i": None}
    btns: list[tk.Button] = []

    def light(i: int) -> None:
        i %= N
        try:
            pico.led("ONE", i, args.bright)
        except PicoError as e:
            status.set(f"Pico error: {e}")
            return
        for k, b in enumerate(btns):
            if k == i:
                b.config(bg=ps.PINK, fg="white", activebackground=ps.PINK, activeforeground="white")
            else:
                b.config(bg=default_bg, fg="black", activebackground=default_bg, activeforeground="black")
        cur["i"] = i
        status.set(f"LED {i} lit")

    def step(d: int) -> None:
        light(0 if cur["i"] is None else cur["i"] + d)

    def all_off() -> None:
        try:
            pico.led("OFF")
        except PicoError as e:
            status.set(f"Pico error: {e}")
            return
        for b in btns:
            b.config(bg=default_bg, fg="black")
        cur["i"] = None
        status.set("Ring off")

    tk.Label(root, text="LED number (0 = first LED after DIN)", font=("Segoe UI", 11, "bold"),
             fg=ps.CHARCOAL).grid(row=0, column=0, columnspan=6, pady=(10, 6))
    for i in range(N):
        b = tk.Button(root, text=str(i), width=5, height=2, font=("Segoe UI", 12),
                      command=lambda i=i: light(i))
        b.grid(row=1 + i // 6, column=i % 6, padx=3, pady=3)
        btns.append(b)
    default_bg = btns[0].cget("bg")

    row = tk.Frame(root)
    row.grid(row=6, column=0, columnspan=6, pady=8)
    tk.Button(row, text="<  previous", width=12, command=lambda: step(-1)).pack(side="left", padx=4)
    tk.Button(row, text="all off", width=10, command=all_off).pack(side="left", padx=4)
    tk.Button(row, text="next  >", width=12, command=lambda: step(1)).pack(side="left", padx=4)
    tk.Label(root, textvariable=status, fg=ps.SLATE).grid(row=7, column=0, columnspan=6, pady=(0, 10))

    root.bind("<Left>", lambda _e: step(-1))
    root.bind("<Right>", lambda _e: step(1))

    def close() -> None:
        try:
            pico.led("OFF")
        except Exception:
            pass
        try:
            pico.close()
        finally:
            root.destroy()

    root.protocol("WM_DELETE_WINDOW", close)
    root.mainloop()


if __name__ == "__main__":
    main()

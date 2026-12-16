"""
mic_test.py - Phone link, step 1: mic test (DESE71003)

Serves a page to an Android phone. The phone captures its microphone, downsamples
to 16 kHz mono int16 and streams 20 ms frames to this laptop over a WebSocket.
The laptop prints the level and receive rate once a second and saves each
session to recordings/mic_<timestamp>.wav so you can listen back.

Run:
    pip install aiohttp
    python mic_test.py
Then open the printed http://<laptop-ip>:8000 address in Chrome on the phone.

The phone page needs a "secure context" for mic access:
  local mode  - add the printed address to chrome://flags ->
                "Insecure origins treated as secure"
  tunnel mode - (later) cloudflared gives an https address, no flag needed
"""
import array
import math
import socket
import time
import wave
from pathlib import Path

from aiohttp import WSMsgType, web

HERE = Path(__file__).parent
REC_DIR = HERE / "recordings"
PORT = 8000
SAMPLE_RATE = 16000          # must match TARGET_RATE in static/mic.html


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


async def index(request):
    return web.FileResponse(HERE / "static" / "mic.html",
                            headers={"Cache-Control": "no-store"})


async def ws_audio(request):
    ws = web.WebSocketResponse(heartbeat=10)
    await ws.prepare(request)
    peer = request.remote

    REC_DIR.mkdir(exist_ok=True)
    wav_path = REC_DIR / f"mic_{time.strftime('%Y%m%d_%H%M%S')}.wav"
    wf = wave.open(str(wav_path), "wb")
    wf.setnchannels(1)
    wf.setsampwidth(2)
    wf.setframerate(SAMPLE_RATE)

    total = 0                 # samples received this session
    t_first = None            # time the first audio frame arrived
    win_n, win_sq, win_peak = 0, 0.0, 0
    last = time.monotonic()
    print(f"\n[{peer}] connected, recording to {wav_path}")

    try:
        async for msg in ws:
            if msg.type == WSMsgType.BINARY:
                data = msg.data
                if len(data) % 2:
                    data = data[:-1]
                wf.writeframes(data)

                samples = array.array("h")
                samples.frombytes(data)
                n = len(samples)
                if n == 0:
                    continue
                now = time.monotonic()
                if t_first is None:
                    t_first = now
                total += n
                win_n += n
                win_sq += sum(s * s for s in samples)
                win_peak = max(win_peak, max(abs(s) for s in samples))

                if now - last >= 1.0:
                    rms = math.sqrt(win_sq / win_n)
                    dbfs = 20 * math.log10(rms / 32768) if rms > 0 else -120.0
                    elapsed = now - t_first
                    rate = total / elapsed if elapsed > 0 else 0.0
                    bar = "#" * int(max(0.0, dbfs + 60) / 2)
                    print(f"  {elapsed:6.1f} s  level {dbfs:6.1f} dBFS  "
                          f"peak {win_peak:5d}  rate {rate:7.0f} S/s  {bar}")
                    win_n, win_sq, win_peak = 0, 0.0, 0
                    last = now

            elif msg.type == WSMsgType.TEXT:
                print(f"  [{peer}] {msg.data}")
            elif msg.type == WSMsgType.ERROR:
                print(f"  [{peer}] socket error: {ws.exception()}")
    finally:
        wf.close()
        print(f"[{peer}] disconnected: {total / SAMPLE_RATE:.1f} s of audio "
              f"saved to {wav_path}")
    return ws


def main():
    app = web.Application()
    app.router.add_get("/", index)
    app.router.add_get("/ws", ws_audio)

    url = f"http://{lan_ip()}:{PORT}"
    print("HERD mic test server")
    print(f"  Open on the phone:  {url}")
    print(f"  Chrome flag value:  {url}")
    print("  Ctrl+C to stop\n")
    web.run_app(app, host="0.0.0.0", port=PORT, print=None)


if __name__ == "__main__":
    main()

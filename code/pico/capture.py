# capture.py - Double Tap burst-capture firmware (Pico H, MicroPython >= 1.22)
#
# What it does
#   Free-runs the RP2040 ADC in round-robin over GP26 -> GP27 -> GP28 (A, B, C)
#   at 500 kS/s aggregate = 166.7 kS/s per channel, 2 us skew between channels.
#   Two DMA channels keep a 60 ms circular buffer full with no CPU involvement
#   (channel "data" copies ADC FIFO -> ring; when it reaches the end it chains to
#   channel "ctl", which rewrites data's write address and restarts it).
#   A viper loop scans each new stretch of samples for |x - baseline| > threshold.
#   After a trigger it waits for the post-trigger samples, stops the ADC and sends
#   ONE burst (pre + post) over USB. Nothing is streamed continuously.
#
# How it is started (by picolink.py on the laptop, through the raw REPL)
#     import capture; capture.run()
#   It is deliberately NOT main.py, so the Pico boots to a normal REPL and
#   Thonny keeps working.
#
# Protocol (laptop -> Pico: one text line per command)
#   PING                         -> PONG <version>
#   CFG <pre_ms> <post_ms> <thr_mV>
#                                -> CFG <pre_ms> <post_ms> <thr_mV> <fs_agg> <ring>
#   GET                          -> CFG ... (current settings)
#   ARM                          -> ARMED <bA> <bB> <bC>   (baselines, ADC counts)
#                                   then either
#                                   CAP <n> <trig> <t_us> <fifo_over> <overrun> <checksum> <total> <elapsed_us>
#                                   <n*2 bytes: uint16 little-endian, interleaved A,B,C,A,B,C,...>
#                                   END
#                                   or, if any line arrives while armed: CANCELLED
#   Q                            -> BYE   (run() returns, ADC back to normal mode)
#   MEM                          -> MEM <free_bytes> <alloc_bytes>
#
# Double-tap mode (cap-1.1; the single-tap commands above are unchanged)
#   DCFG <gap_ms> <rearm_pct> <env_ms> <quiet_ms> [<min_gap_ms>]
#                                -> DCFG <gap_ms> <rearm_pct> <env_ms> <quiet_ms> <min_gap_ms>
#       gap_ms     longest gap between tap 1 and tap 2 that counts as a double tap
#       min_gap_ms tap 2 is only looked for from min_gap_ms after tap 1 (cap-1.2, default 100)
#       rearm_pct  report only (cap-1.2): when every disc has stayed below rearm_pct % of the
#       quiet_ms   threshold for quiet_ms in a row (the ringing has died). In cap-1.1 this gated
#                  tap 2, but the desk's slow wobble (T008) made it unreliable.
#       env_ms     length of the 1 ms envelope recorded after the start of tap 1's snapshot
#       Trigger (cap-1.3): in double-tap mode both taps are detected on FAST RISES - each sample
#       minus the mean of the previous 2 ms of the same channel (causal high-pass, as in the
#       analysis onset filter) - compared with the CFG threshold. This ignores the desk's slow
#       ~47 Hz wobble and the pre-tap hump (T008/T009). The fast rise must stay above the
#       threshold for 3 samples in a row on one disc, so single-sample ADC spikes can't fire it.
#       Single-tap ARM is unchanged.
#       cap-1.4: the filter runs one disc at a time (fewer branches per sample) and DARM runs
#       the CPU at 200 MHz (ADC timing is unaffected: it has its own 48 MHz clock). T010 showed
#       cap-1.3 could not keep up at 125 MHz (ring overrun on every event). DCAP also reports
#       how far behind the processing got (max_lag, interleaved samples; overrun above 25500).
#   DARM                         -> ARMED <bA> <bB> <bC>, then either
#                                   DCAP <n> <trig1> <trig2> <gap> <rearm> <nb> <fifo_over> <overrun>
#                                        <cks1> <cks2> <cks_env> <total> <elapsed_us> <per_block> <max_lag>
#                                   <n*2 bytes: tap-1 snapshot, interleaved A,B,C as in CAP>
#                                   <n*2 bytes: tap-2 snapshot - only if trig2 >= 0>
#                                   <nb*per_block*2 bytes: envelope, uint16 counts, block-major:
#                                    raw A,B,C (max |x - baseline|) then fast-rise A,B,C (max |hp|)>
#                                   END
#                                   or CANCELLED (a line arrived before tap 1)
#       Both snapshots use the CFG pre/post/threshold at full speed (500 kS/s). trig1/trig2 =
#       interleaved index of the crossing inside its snapshot (-1 = no tap 2). gap = tap-2
#       crossing minus tap-1 crossing, rearm = ringing-died point minus tap-1 crossing (interleaved
#       samples, -1 = never). Envelope block k covers interleaved samples
#       [s1 + 500k, s1 + 500(k+1)) of the stream, s1 = start of the tap-1 snapshot, and holds
#       max |x - baseline| per channel (1 ms per block).
#
# LED ring (cap-1.5; capture commands above are unchanged)
#   24 x WS2812B on GP15 (pin 20) via 510 ohm, powered from VBUS through a 1N4001 (~4.3 V),
#   own GND wire to pin 18. A warm arc is drawn straight into the NeoPixel byte buffer by a
#   viper function, so animating allocates nothing (DIAG / SNAP run with gc disabled).
#   LED OFF                      -> LED OFF ok
#   LED ARC <deg> <bright>       -> LED ARC ok        5-LED warm arc pointing at <deg>
#   LED FULL <bright>            -> LED FULL ok       all 24 LEDs warm
#   LED ONE <i> <bright>         -> LED ONE ok        only LED number i (0 = first after DIN), cap-1.6
#   LED GLIDE <deg> <ms> <bright> -> LED GLIDE ok <frames> <elapsed_us>      (cap-1.7, product glide)
#       Glides the arc from where it is now to <deg> over <ms> (eased, 50 frames/s), then holds it.
#       Blocking: send it between events, never while armed (T067: frame writes put 1-2-sample
#       spikes on the discs). If no arc is lit, the arc appears at <deg> straight away.
#   LED ARC/GLIDE take an optional last argument <width> (cap-1.8): arc fall-off in 1/256 LED,
#       256-1536 (default 768 = 5 lit LEDs; 384 ~ 3 lit, 1152 ~ 9 lit). A glide eases the width too.
#   LED DOTS <n> <bright>        -> LED DOTS ok       n single LEDs evenly spaced, the first at 0 deg
#       (cap-1.8, shows Hearth's mode number; clears the arc - send ARC afterwards to restore it)
#   LED SLOTS <144 hex chars>    -> LED SLOTS ok      paint the ring from 24 RRGGBB colours in angle order:
#       slot i points at i*15 deg (0 = disc A, anticlockwise), so the laptop needs no ring calibration
#       (cap-1.9, Balance pie). Each LED is capped at LED_MAX per channel and LED_PIX_SUM over R+G+B.
#   LED GLOW <deg> <bright> <width>
#                                -> LED GLOW ok       voice glow (cap-2.0, calmer mapping cap-2.1): an arc at
#       <deg>, base brightness <bright>, that the laptop nudges with single characters, also WHILE
#       ARMED FOR A DOUBLE TAP (they do not cancel it):
#         ~      speech beat: a soft brightness swell (rises over ~60 ms, fades over ~0.3 s; close
#                beats merge into a steady glow)
#         a..p   loudness step 0..15 -> arc width, from <width> up to LED_WMAX, eased over ~0.3 s
#       The animation runs here, while waiting for tap 1 only: from tap 1 until the capture has been
#       sent the ring is frozen, so LED writes never fall inside a recorded tap (T067: frame writes
#       give 1-2-sample spikes that the 3-in-a-row trigger ignores, but they would sit in snapshots).
#       Nothing is allocated (gc is off while armed). Any other LED command stops the glow.
#   LED SWEEP <a> <b> <leg_ms> <bright>
#                                -> LED SWEEP ok      arc glides a -> b -> a ... (eased, 50 frames/s)
#       The sweep only advances inside DIAG and SNAP (it is a noise-test load, not the product
#       glide). <bright> is 0-255 of the warm colour, capped at LED_MAX. <deg>: 0 = towards
#       disc A, anticlockwise; LED0_DEG / LED_DIR map it to LED numbers (set by calibration).
#   SNAP                         -> SNAP <n> <wpos> <fifo_over> <checksum> <elapsed_us>
#                                   <n*2 bytes: the whole 60 ms ring, raw, uint16 LE> END
#       Free-runs the capture engine (no trigger) until the ring has been refilled, then sends
#       it. Ring index i holds channel i % 3; the oldest sample is at <wpos>.
#   DIAG also advances an active LED SWEEP and reports "DIAG led_frames <n>".
#
# Data layout: sample k of a burst belongs to channel k % 3 (0 = A, 1 = B, 2 = C).
# <trig> is the interleaved index of the first threshold crossing within the burst.

import sys, time, gc, array, select, micropython, uctypes
from machine import ADC, Pin, mem32, freq
import rp2
import neopixel

VERSION = "cap-2.1"

# ---- RP2040 registers -------------------------------------------------------
ADC_BASE = 0x4004C000
ADC_CS = ADC_BASE + 0x00
ADC_FCS = ADC_BASE + 0x08
ADC_FIFO = ADC_BASE + 0x0C
ADC_DIV = ADC_BASE + 0x10
CS_EN = 1 << 0
CS_START_MANY = 1 << 3
CS_READY = 1 << 8
CS_RROBIN_ABC = 0b00111 << 16      # AIN0, AIN1, AIN2
FCS_EN = 1 << 0
FCS_DREQ_EN = 1 << 3
FCS_EMPTY = 1 << 8
FCS_UNDER = 1 << 10
FCS_OVER = 1 << 11
FCS_THRESH1 = 1 << 24

DMA_BASE = 0x50000000
DMA_INTR = DMA_BASE + 0x400       # raw interrupt status (write 1 to clear)
DMA_INTE0 = DMA_BASE + 0x404
DMA_INTE1 = DMA_BASE + 0x414
DMA_ABORT = DMA_BASE + 0x444
DMA_CTRL_TRIG = 0x0C               # offsets within a channel's register block
DMA_AL1_CTRL = 0x10                # CTRL alias that does NOT trigger the channel
DMA_AL2_WRITE_ADDR_TRIG = 0x2C     # offset within a channel's register block
DREQ_ADC = 36

# ---- capture constants --------------------------------------------------------
FS_AGG = 500000                    # DIV = 0 -> back-to-back, 96 cycles @ 48 MHz
RING = 30000                       # samples, multiple of 3 -> 60 ms, 60 KB
MARGIN = 4500                      # samples kept free so stop latency can't eat pre-trigger data
MV_PER_COUNT = 3300 / 4096

cfg = {"pre_ms": 10, "post_ms": 40, "thr_mv": 80}

buf = None
buf_addr = 0
prm = array.array("i", [0] * 8)    # parameter block shared with the viper functions
prm_addr = uctypes.addressof(prm)
mprm = array.array("i", [0] * 12)  # parameter block for _vmaxdev (DIAG)
mprm_addr = uctypes.addressof(mprm)
reload_src = array.array("I", [0])
ch_data = None
ch_ctl = None
last_stop = (0, 0, 0)              # (abort_us, intr_seen, abort_timed_out) of the last _dma_stop
out = sys.stdout.buffer

# double-tap mode
DBL_MAX_N = 15000                  # samples per snapshot (30 ms) -> 30 KB each at most
ENV_BLOCK = 500                    # interleaved samples per envelope block = 1 ms
dcfg = {"gap_ms": 400, "rearm_pct": 50, "env_ms": 450, "quiet_ms": 5, "min_gap_ms": 100}
snap1 = None
snap2 = None
env = None
HP_MS = 2                          # fast-rise trigger: subtract the mean of the previous 2 ms
HP_W = 333                         # = 2 ms of one channel at 166.7 kS/s
HP_LAG = 3 * HP_W                  # interleaved samples back to the one leaving the window
ENV_PER = 6                        # envelope values per block: raw A,B,C + fast-rise A,B,C
DBL_FREQ = 200000000               # CPU clock during DARM (default 125 MHz is too slow, T010)
HP_RUN = 3                         # fast rise must stay above the threshold for 3 samples in a row
                                   # (18 us) on one disc: rejects the ADC's single-sample spikes
tprm = array.array("i", [0] * 28)  # fast-rise state for the tap-1 search
tprm_addr = uctypes.addressof(tprm)
eprm = array.array("i", [0] * 28)  # fast-rise state for the envelope / tap-2 search
eprm_addr = uctypes.addressof(eprm)
sprm = array.array("i", [0] * 8)   # scratch for _vsums
sprm_addr = uctypes.addressof(sprm)


# ---- fast loops (viper) ---------------------------------------------------------
@micropython.viper
def _vscan(b: int, q_addr: int) -> int:
    # q: [start, end, chan_of_start, baseA, baseB, baseC, thr]
    p = ptr16(b)
    q = ptr32(q_addr)
    i = q[0]
    end = q[1]
    c = q[2]
    b0 = q[3]
    b1 = q[4]
    b2 = q[5]
    thr = q[6]
    while i < end:
        x = int(p[i])
        if c == 0:
            d = x - b0
        elif c == 1:
            d = x - b1
        else:
            d = x - b2
        if d < 0:
            d = 0 - d
        if d > thr:
            return i
        i += 1
        c += 1
        if c == 3:
            c = 0
    return -1


@micropython.viper
def _vsums(b: int, q_addr: int):
    # q: [start, end, chan_of_start] -> writes per-channel sums to q[3], q[4], q[5]
    p = ptr16(b)
    q = ptr32(q_addr)
    i = q[0]
    end = q[1]
    c = q[2]
    s0 = 0
    s1 = 0
    s2 = 0
    while i < end:
        x = int(p[i])
        if c == 0:
            s0 += x
        elif c == 1:
            s1 += x
        else:
            s2 += x
        i += 1
        c += 1
        if c == 3:
            c = 0
    q[3] = s0
    q[4] = s1
    q[5] = s2


@micropython.viper
def _vmaxdev(b: int, q_addr: int):
    # q: [start, end, chan, bA, bB, bC, -, -, maxA, maxB, maxC] (max |x - b| kept in q[8..10])
    p = ptr16(b)
    q = ptr32(q_addr)
    i = q[0]
    end = q[1]
    c = q[2]
    b0 = q[3]
    b1 = q[4]
    b2 = q[5]
    m0 = q[8]
    m1 = q[9]
    m2 = q[10]
    while i < end:
        x = int(p[i])
        if c == 0:
            d = x - b0
            if d < 0:
                d = 0 - d
            if d > m0:
                m0 = d
        elif c == 1:
            d = x - b1
            if d < 0:
                d = 0 - d
            if d > m1:
                m1 = d
        else:
            d = x - b2
            if d < 0:
                d = 0 - d
            if d > m2:
                m2 = d
        i += 1
        c += 1
        if c == 3:
            c = 0
    q[8] = m0
    q[9] = m1
    q[10] = m2


@micropython.viper
def _vsum(b: int, start: int, end: int) -> int:
    p = ptr16(b)
    s = 0
    i = start
    while i < end:
        s += int(p[i])
        i += 1
    return s


@micropython.viper
def _vhp(b: int, q_addr: int, ch: int):
    # Fast-rise (causal high-pass) pass over ONE channel (ch) of n interleaved ring samples
    # starting at ring index q[0] (channel of that sample = q[2]); stride 3, no per-sample
    # channel switching.
    # q: [0] ring start, [1] n, [2] channel of first, [3..5] running sums of the previous W
    #    samples per channel, [6] W*thr, [7] W, [8] lag (=3W), [9] RING, [10..12] baselines,
    #    [13..15] max |x - base| (raw), [16..18] max |W*x - sum| (fast rise, x W),
    #    [19] detect from offset, [20] detect to offset (interleaved offsets in this pass),
    #    [21] earliest offset over the channels done so far where a channel has had
    #    |W*x - sum| > W*thr for q[22] samples in a row inside [19, 20) (or -1; caller sets -1),
    #    [23..25] per-channel run counters (kept between calls),
    #    [26] offset of this channel's first sample, [27] number of its samples (set by _hp_run)
    p = ptr16(b)
    q = ptr32(q_addr)
    off = q[26]
    m = q[27]
    ring = q[9]
    lag = q[8]
    ri = q[0] + off
    if ri >= ring:
        ri -= ring
    ro = ri - lag
    if ro < 0:
        ro += ring
    s = q[3 + ch]
    wthr = q[6]
    w = q[7]
    bb = q[10 + ch]
    rm = q[13 + ch]
    hm = q[16 + ch]
    dlo = q[19]
    dhi = q[20]
    need = q[22]
    run = q[23 + ch]
    res = -1
    k = off
    j = 0
    while j < m:
        x = int(p[ri])
        h = w * x - s
        s += x - int(p[ro])
        if h < 0:
            h = 0 - h
        d = x - bb
        if d < 0:
            d = 0 - d
        if h > hm:
            hm = h
        if d > rm:
            rm = d
        if h > wthr:
            run += 1
            if res < 0 and run >= need and k >= dlo and k < dhi:
                res = k
        else:
            run = 0
        ri += 3
        if ri >= ring:
            ri -= ring
        ro += 3
        if ro >= ring:
            ro -= ring
        k += 3
        j += 1
    q[3 + ch] = s
    q[13 + ch] = rm
    q[16 + ch] = hm
    q[23 + ch] = run
    if res >= 0:
        if q[21] < 0 or res < q[21]:
            q[21] = res


# ---- hardware helpers --------------------------------------------------------------
def _say(s):
    out.write((s + "\n").encode())


def _wpos():
    # ring index the DMA will write next (may equal RING for an instant before reload)
    return (ch_data.write - buf_addr) >> 1


def _adc_stop():
    mem32[ADC_CS] = mem32[ADC_CS] & ~CS_START_MANY
    t0 = time.ticks_ms()
    while not (mem32[ADC_CS] & CS_READY):
        if time.ticks_diff(time.ticks_ms(), t0) > 10:
            break


def _fifo_drain():
    n = 0
    while not (mem32[ADC_FCS] & FCS_EMPTY) and n < 16:
        mem32[ADC_FIFO]
        n += 1
    mem32[ADC_FCS] = mem32[ADC_FCS] | FCS_UNDER | FCS_OVER   # write-1-to-clear flags


def _dma_stop():
    # Safe stop for two chained channels, with the RP2040-E13 workaround: aborting a
    # channel that is paused mid-transfer (ours is, once the ADC stops) can raise a
    # spurious IRQ and must not be waited on forever.
    global last_stop
    d = DMA_BASE + 0x40 * ch_data.channel
    c = DMA_BASE + 0x40 * ch_ctl.channel
    mask = (1 << ch_data.channel) | (1 << ch_ctl.channel)
    # 1. unchain (CHAIN_TO = itself) and disable both, via the non-triggering alias
    ctrl = mem32[d + DMA_CTRL_TRIG] & 0x00FFFFFF
    mem32[d + DMA_AL1_CTRL] = ((ctrl & ~(0xF << 11)) | (ch_data.channel << 11)) & ~1
    mem32[c + DMA_AL1_CTRL] = (mem32[c + DMA_CTRL_TRIG] & 0x00FFFFFF) & ~1
    # 2. mask our channels' interrupts while aborting
    e0 = mem32[DMA_INTE0]
    e1 = mem32[DMA_INTE1]
    mem32[DMA_INTE0] = e0 & ~mask
    mem32[DMA_INTE1] = e1 & ~mask
    # 3. abort, bounded wait
    t0 = time.ticks_us()
    mem32[DMA_ABORT] = mask
    timed_out = 0
    while mem32[DMA_ABORT] & mask:
        if time.ticks_diff(time.ticks_us(), t0) > 5000:
            timed_out = 1
            break
    dt = time.ticks_diff(time.ticks_us(), t0)
    # 4. clear any interrupt the abort raised, then restore the masks
    seen = mem32[DMA_INTR] & mask
    mem32[DMA_INTR] = mask
    mem32[DMA_INTE0] = e0
    mem32[DMA_INTE1] = e1
    last_stop = (dt, seen, timed_out)


def _start():
    _adc_stop()
    _dma_stop()
    _fifo_drain()
    mem32[ADC_DIV] = 0
    mem32[ADC_FCS] = FCS_EN | FCS_DREQ_EN | FCS_THRESH1 | FCS_UNDER | FCS_OVER
    reload_src[0] = buf_addr
    c_ctl = ch_ctl.pack_ctrl(size=2, inc_read=False, inc_write=False, treq_sel=0x3F,
                             chain_to=ch_ctl.channel, irq_quiet=True)
    ch_ctl.config(read=reload_src,
                  write=DMA_BASE + 0x40 * ch_data.channel + DMA_AL2_WRITE_ADDR_TRIG,
                  count=1, ctrl=c_ctl, trigger=False)
    c_dat = ch_data.pack_ctrl(size=1, inc_read=False, inc_write=True, treq_sel=DREQ_ADC,
                              chain_to=ch_ctl.channel, irq_quiet=True)
    ch_data.config(read=ADC_FIFO, write=buf_addr, count=RING, ctrl=c_dat, trigger=True)
    mem32[ADC_CS] = CS_EN | CS_RROBIN_ABC                    # AINSEL = 0 -> A first
    mem32[ADC_CS] = CS_EN | CS_RROBIN_ABC | CS_START_MANY
    return time.ticks_us()


def _scan(a, b):
    # absolute sample numbers [a, b) -> absolute index of first crossing, or -1
    n = b - a
    while n > 0:
        ra = a % RING
        seg = min(n, RING - ra)
        prm[0] = ra
        prm[1] = ra + seg
        prm[2] = a % 3
        i = _vscan(buf_addr, prm_addr)
        if i >= 0:
            return a + (i - ra)
        a += seg
        n -= seg
    return -1


def _sizes():
    pre = (int(cfg["pre_ms"] * FS_AGG) // 1000) // 3 * 3
    post = (int(cfg["post_ms"] * FS_AGG) // 1000) // 3 * 3
    return pre, post


def _cfg_line():
    return "CFG %g %g %g %d %d" % (cfg["pre_ms"], cfg["post_ms"], cfg["thr_mv"], FS_AGG, RING)


# ---- LED ring (cap-1.5) ----------------------------------------------------------------
LED_PIN = 15                       # GP15 = physical pin 20
LED_N = 24
LED_MAX = 80                       # brightness cap, 0-255 scale of the warm colour
# Recalibrated 15 Dec 2026 after the LED ring was changed (led_calibrate.py): LED 18 points at 0 deg
# (disc A); numbering still clockwise from above (LED 10 at 120 deg checked), so LED 2 at
# 240 deg (disc C) and LED 0 points at 270 deg. (13 Dec: LED 19 at 0 deg, LED0_DEG 285; 6 Dec, old
# breadboard: LED 16 at 0 deg, LED0_DEG 240.)
LED0_DEG = 270                     # direction LED 0 points to (0 = towards disc A, anticlockwise)
LED_DIR = -1                       # +1: LED number increases anticlockwise, -1: clockwise
LED_WIDTH = 768                    # arc fall-off, 1/256 LED (3 LEDs -> 5 lit LEDs)
LED_K = 65536 // LED_WIDTH         # so the viper code needs no division
LED_WMIN, LED_WMAX = 256, 1536     # allowed arc widths (cap-1.8)
LED_PIX_SUM = 120                  # max R+G+B per LED for SLOTS (all 24 lit ~ T067's full warm ring)
GLOW_BEAT_B = 10 * 256             # cap-2.1: brightness added per speech beat (x256)
GLOW_PULSE_MAX = 28 * 256          # most the beats can add on top of the base brightness
GLOW_ATTACK = 80                   # /256 per 20 ms frame: swell follows its target in ~60 ms
GLOW_FADE = 240                    # /256 per frame: the swell's target fades with ~0.3 s time constant
GLOW_W_EASE = 16                   # /256 per frame: width eases to the loudness width in ~0.3 s
GLOW_FRAME_US = 20000
# gl: [active, centre (1/256 LED), width now, width target, swell now, swell target, next frame,
#      base brightness, width in silence]   (brightness values x256)
gl = array.array("i", [0] * 9)
gb1 = bytearray(1)                 # one-byte read buffer for glow characters (no allocation)
LED_FRAME_US = 20000               # 50 frames/s while sweeping
WARM = (255, 100, 0)               # R, G, B at full brightness
led = None
led_addr = 0
lprm = array.array("i", [0] * 8)   # [pos, width, k, r, g, b, n]
lprm_addr = uctypes.addressof(lprm)
# anim: [active, t0_us, leg_us, pos_a, pos_b, next_frame_us, r, g, b, frames]
anim = array.array("i", [0] * 10)
lcur = array.array("i", [-1])      # centre of the lit arc, 1/256 LED (-1 = no arc lit)
lw = array.array("i", [LED_WIDTH, LED_K])   # current arc width and its 65536 // width (cap-1.8)


@micropython.viper
def _vrender(b: int, q_addr: int):
    # one warm arc centred at q[0] (1/256 LED), linear fall-off over q[1]; GRB bytes
    p = ptr8(b)
    q = ptr32(q_addr)
    pos = q[0]
    width = q[1]
    k = q[2]
    r = q[3]
    g = q[4]
    bl = q[5]
    n = q[6]
    full = n * 256
    half = full >> 1
    i = 0
    while i < n:
        d = i * 256 - pos
        while d < 0:
            d += full
        while d >= full:
            d -= full
        if d > half:
            d = full - d
        j = 3 * i
        if d < width:
            w = (width - d) * k
            p[j] = (g * w) >> 16
            p[j + 1] = (r * w) >> 16
            p[j + 2] = (bl * w) >> 16
        else:
            p[j] = 0
            p[j + 1] = 0
            p[j + 2] = 0
        i += 1


def _deg_pos(deg):
    # direction in degrees (0 = disc A, anticlockwise) -> arc centre in 1/256 LED
    return (LED_DIR * (int(float(deg)) - LED0_DEG) * 256 * LED_N // 360) % (LED_N * 256)


def _rgb(bright):
    br = min(LED_MAX, max(0, int(float(bright))))
    return WARM[0] * br // 255, WARM[1] * br // 255, WARM[2] * br // 255


def _width(arg, default):
    # optional <width> argument -> clamped int (cap-1.8)
    try:
        return min(LED_WMAX, max(LED_WMIN, int(float(arg))))
    except (TypeError, ValueError):
        return default


def _set_width(w):
    lw[0] = w
    lw[1] = 65536 // w


def _led_draw(pos, r, g, b):
    lprm[0] = pos
    lprm[1] = lw[0]
    lprm[2] = lw[1]
    lprm[3] = r
    lprm[4] = g
    lprm[5] = b
    lprm[6] = LED_N
    _vrender(led_addr, lprm_addr)
    led.write()


def _led_tick():
    # advance an active LED SWEEP by one frame if it is due (no allocation)
    now = time.ticks_us()
    if time.ticks_diff(now, anim[5]) < 0:
        return
    nxt = time.ticks_add(anim[5], LED_FRAME_US)
    if time.ticks_diff(now, nxt) > 0:            # fell behind: don't try to catch up
        nxt = time.ticks_add(now, LED_FRAME_US)
    anim[5] = nxt
    el = time.ticks_diff(now, anim[1])
    leg = anim[2]
    m = el // leg
    u = ((el - m * leg) * 256) // leg            # 0..255 through this leg
    e = (u * u * (768 - 2 * u)) >> 16            # smoothstep, 0..256
    if m & 1:
        pos = anim[4] + (((anim[3] - anim[4]) * e) >> 8)
    else:
        pos = anim[3] + (((anim[4] - anim[3]) * e) >> 8)
    _led_draw(pos, anim[6], anim[7], anim[8])
    anim[9] += 1


def _led_off():
    anim[0] = 0
    lcur[0] = -1
    led.fill((0, 0, 0))
    led.write()


def _led_glide(deg, ms, bright, width=None):
    r, g, b = _rgb(bright)
    pb = _deg_pos(deg)
    pa = lcur[0]
    wa = lw[0]
    wb = _width(width, wa)                       # no width given: keep the current one
    tt = max(0, int(float(ms))) * 1000
    frames = 0
    t0 = time.ticks_us()
    if pa >= 0 and tt > 0:
        full = LED_N * 256
        d = (pb - pa) % full
        if d > full // 2:
            d -= full
        nxt = t0
        while True:
            el = time.ticks_diff(time.ticks_us(), t0)
            if el >= tt:
                break
            u = (el * 256) // tt
            e = (u * u * (768 - 2 * u)) >> 16
            _set_width(wa + (((wb - wa) * e) >> 8))
            _led_draw(pa + ((d * e) >> 8), r, g, b)
            frames += 1
            nxt = time.ticks_add(nxt, LED_FRAME_US)
            w = time.ticks_diff(nxt, time.ticks_us())
            if w > 0:
                time.sleep_us(w)
    _set_width(wb)
    _led_draw(pb, r, g, b)
    lcur[0] = pb
    return frames + 1, time.ticks_diff(time.ticks_us(), t0)


def _glow_byte(c):
    # '~' = speech beat -> brightness swell; 'a'..'p' = loudness step -> width (cap-2.1). No allocation.
    if c == 126:
        x = gl[5] + GLOW_BEAT_B
        gl[5] = x if x < GLOW_PULSE_MAX else GLOW_PULSE_MAX
    elif 97 <= c <= 112:
        gl[3] = gl[8] + (c - 97) * (LED_WMAX - gl[8]) // 15


def _glow_draw():
    w = gl[2]
    lw[0] = w
    lw[1] = 65536 // w
    br = (gl[7] + gl[4]) >> 8
    if br > LED_MAX:
        br = LED_MAX
    _led_draw(gl[1], WARM[0] * br // 255, WARM[1] * br // 255, WARM[2] * br // 255)


def _glow_tick():
    # one animation frame if due (called while waiting for tap 1 only)
    now = time.ticks_us()
    if time.ticks_diff(now, gl[6]) < 0:
        return
    gl[6] = time.ticks_add(now, GLOW_FRAME_US)
    ch = 0
    w = gl[2]                                   # width eases towards the loudness width
    d = gl[3] - w
    if d:
        w = gl[3] if -16 < d < 16 else w + ((d * GLOW_W_EASE) >> 8)
        gl[2] = w
        ch = 1
    t = gl[5]                                   # swell target fades ...
    if t:
        t = (t * GLOW_FADE) >> 8
        if t < 64:
            t = 0
        gl[5] = t
    p = gl[4]                                   # ... and the swell follows it smoothly (soft rise)
    d = t - p
    if d:
        p = t if -64 < d < 64 else p + ((d * GLOW_ATTACK) >> 8)
        gl[4] = p
        ch = 1
    if ch:
        _glow_draw()


def _glow_strip(line):
    # glow characters can be left over in front of a command line (sent just as a tap began)
    i = 0
    while i < len(line) and (line[i] == "~" or "a" <= line[i] <= "p"):
        _glow_byte(ord(line[i]))
        i += 1
    return line[i:] if i else line


def _led_cmd(parts):
    sub = parts[1].upper() if len(parts) > 1 else "?"
    if sub != "GLOW":
        gl[0] = 0                                # any other LED command stops the voice glow
    if sub == "OFF":
        _led_off()
    elif sub == "ARC" and len(parts) >= 4:
        anim[0] = 0
        if len(parts) >= 5:
            _set_width(_width(parts[4], lw[0]))
        r, g, b = _rgb(parts[3])
        lcur[0] = _deg_pos(parts[2])
        _led_draw(lcur[0], r, g, b)
    elif sub == "GLIDE" and len(parts) >= 5:
        anim[0] = 0
        n, el = _led_glide(parts[2], parts[3], parts[4], parts[5] if len(parts) >= 6 else None)
        _say("LED GLIDE ok %d %d" % (n, el))
        return
    elif sub == "FULL" and len(parts) >= 3:
        anim[0] = 0
        lcur[0] = -1
        led.fill(_rgb(parts[2]))
        led.write()
    elif sub == "SLOTS" and len(parts) >= 3 and len(parts[2]) == 6 * LED_N:
        anim[0] = 0
        lcur[0] = -1
        h = parts[2]
        for i in range(LED_N):
            r, g, b = (min(LED_MAX, int(h[6 * i + 2 * c:6 * i + 2 * c + 2], 16)) for c in range(3))
            s = r + g + b
            if s > LED_PIX_SUM:
                r, g, b = r * LED_PIX_SUM // s, g * LED_PIX_SUM // s, b * LED_PIX_SUM // s
            led[(_deg_pos(i * 360 // LED_N) + 128) // 256 % LED_N] = (r, g, b)
        led.write()
    elif sub == "GLOW" and len(parts) >= 5:
        anim[0] = 0
        lcur[0] = _deg_pos(parts[2])
        gl[1] = lcur[0]
        gl[8] = gl[2] = gl[3] = _width(parts[4], 512)
        gl[4] = gl[5] = 0
        gl[7] = min(LED_MAX, max(0, int(float(parts[3])))) * 256
        gl[6] = time.ticks_us()
        gl[0] = 1
        _glow_draw()
    elif sub == "DOTS" and len(parts) >= 4:
        anim[0] = 0
        lcur[0] = -1
        k = max(1, min(LED_N, int(float(parts[2]))))
        led.fill((0, 0, 0))
        for j in range(k):
            led[(_deg_pos(j * 360 // k) + 128) // 256 % LED_N] = _rgb(parts[3])
        led.write()
    elif sub == "ONE" and len(parts) >= 4:
        anim[0] = 0
        lcur[0] = -1
        led.fill((0, 0, 0))
        led[int(parts[2]) % LED_N] = _rgb(parts[3])
        led.write()
    elif sub == "SWEEP" and len(parts) >= 6:
        anim[0] = 0
        full = LED_N * 256
        pa = _deg_pos(parts[2])
        d = (_deg_pos(parts[3]) - pa) % full
        if d > full // 2:
            d -= full
        r, g, b = _rgb(parts[5])
        t0 = time.ticks_us()
        anim[1] = t0
        anim[2] = max(100, int(float(parts[4]))) * 1000
        anim[3] = pa
        anim[4] = pa + d
        anim[5] = t0
        anim[6] = r
        anim[7] = g
        anim[8] = b
        anim[9] = 0
        _led_draw(pa, r, g, b)
        lcur[0] = -1
        anim[0] = 1
    else:
        _say("ERR LED: use LED OFF | ARC <deg> <bright> [width] | FULL <bright> | ONE <i> <bright> | "
             "GLIDE <deg> <ms> <bright> [width] | DOTS <n> <bright> | SLOTS <144 hex> | GLOW <deg> <bright> <width> | "
             "SWEEP <a> <b> <leg_ms> <bright>")
        return
    _say("LED %s ok" % sub)


# ---- one armed capture ---------------------------------------------------------------
def _arm(poll):
    """Arm, wait for a trigger, send one burst. Returns a command line that arrived
    while armed (that line cancelled the capture), else None."""
    pre, post = _sizes()
    n = pre + post
    thr = int(cfg["thr_mv"] / MV_PER_COUNT + 0.5)
    gc.collect()
    gc.disable()
    try:
        t_start = _start()
        last = 0
        total = 0
        shifted = 0

        # 1. fill the pre-trigger window (first pass: ring index == absolute index)
        while total < pre:
            cur = _wpos()
            total += (cur - last) % RING
            last = cur
        b0 = min(300, pre // 2) // 3 * 3
        prm[0] = b0
        prm[1] = pre
        prm[2] = 0
        _vsums(buf_addr, prm_addr)
        per = (pre - b0) // 3
        base = (prm[3] / per, prm[4] / per, prm[5] / per)
        prm[3] = int(base[0] + 0.5)
        prm[4] = int(base[1] + 0.5)
        prm[5] = int(base[2] + 0.5)
        prm[6] = thr
        _say("ARMED %.1f %.1f %.1f" % base)

        # 2. scan for the trigger
        scan_from = pre
        k = 0
        while True:
            cur = _wpos()
            total += (cur - last) % RING
            last = cur
            if total > scan_from:
                t = _scan(scan_from, total)
                if t >= 0:
                    break
                scan_from = total
            k += 1
            if k >= 50:
                k = 0
                for _ in poll.ipoll(0):
                    line = sys.stdin.readline()
                    _adc_stop()
                    _dma_stop()
                    _fifo_drain()
                    _say("CANCELLED")
                    return line
                if total > 300000000:          # keep counters small-int
                    sh = (scan_from // RING - 1) * RING
                    total -= sh
                    scan_from -= sh
                    shifted += sh
        t_us = time.ticks_us()

        # 3. collect the post-trigger samples
        s = (t - pre) // 3 * 3                  # burst starts on channel A
        end = s + n
        while total < end:
            cur = _wpos()
            total += (cur - last) % RING
            last = cur
        over = 1 if (mem32[ADC_FCS] & FCS_OVER) else 0
        _adc_stop()
        time.sleep_us(50)
        cur = _wpos()
        total += (cur - last) % RING
        last = cur
        elapsed = time.ticks_diff(time.ticks_us(), t_start)
        _dma_stop()
        _fifo_drain()
        overrun = 1 if total > s + RING else 0
    finally:
        gc.enable()

    # 4. send the burst (straight from the ring, no copy)
    rs = s % RING
    seg1 = min(n, RING - rs)
    cks = _vsum(buf_addr, rs, rs + seg1)
    if n > seg1:
        cks += _vsum(buf_addr, 0, n - seg1)
    _say("CAP %d %d %d %d %d %d %d %d" % (n, t - s, t_us, over, overrun, cks,
                                          total + shifted, elapsed))
    mv = memoryview(buf)
    out.write(mv[2 * rs: 2 * (rs + seg1)])
    if n > seg1:
        out.write(mv[0: 2 * (n - seg1)])
    _say("END")
    return None


# ---- double-tap capture -----------------------------------------------------------------
def _dbl_alloc(n, nb):
    """Snapshot and envelope buffers, allocated once and re-used (re-made only if the size changes)."""
    global snap1, snap2, env
    if snap1 is None or len(snap1) < 2 * n:          # cap-1.7a: made at full size in run(), re-used
        snap1 = None
        snap2 = None
        gc.collect()
        snap1 = bytearray(2 * n)
        snap2 = bytearray(2 * n)
    if env is None or len(env) < ENV_PER * nb:
        env = None
        gc.collect()
        env = array.array("H", [0] * (ENV_PER * nb))


def _copy_out(dst, s, n):
    """Copy n interleaved samples starting at absolute sample s from the ring into dst."""
    rs = s % RING
    seg1 = min(n, RING - rs)
    src = memoryview(buf)
    d = memoryview(dst)
    d[0: 2 * seg1] = src[2 * rs: 2 * (rs + seg1)]
    if n > seg1:
        d[2 * seg1: 2 * n] = src[0: 2 * (n - seg1)]


def _hp_init(q, a):
    """Fast-rise state q: running sums of the HP_W samples per channel before absolute sample a."""
    q[3] = 0
    q[4] = 0
    q[5] = 0
    q[23] = 0
    q[24] = 0
    q[25] = 0
    st = a - HP_LAG
    n = HP_LAG
    while n > 0:
        rs = st % RING
        seg = min(n, RING - rs)
        sprm[0] = rs
        sprm[1] = rs + seg
        sprm[2] = st % 3
        _vsums(buf_addr, sprm_addr)                    # sums come back per channel A, B, C
        q[3] += sprm[3]
        q[4] += sprm[4]
        q[5] += sprm[5]
        st += seg
        n -= seg


def _hp_run(q, a, n, dlo, dhi):
    """Fast-rise pass over absolute samples [a, a + n). Detection allowed at offsets [dlo, dhi).
    Returns the offset of the first fast rise above the threshold, or -1."""
    q[0] = a % RING
    q[1] = n
    q[2] = a % 3
    q[19] = dlo
    q[20] = dhi
    q[21] = -1
    qa = uctypes.addressof(q)
    c0 = a % 3
    for ch in (0, 1, 2):
        off = (ch - c0) % 3
        if off < n:
            q[26] = off
            q[27] = (n - off + 2) // 3
            _vhp(buf_addr, qa, ch)
    return q[21]


def _darm(poll):
    """Arm for a double tap. Both taps are found on fast rises (sample minus the mean of the
    previous 2 ms). Full-speed snapshot around tap 1, then from min_gap_ms after tap 1 look for
    tap 2 (up to gap_ms after tap 1) and snapshot it too; meanwhile record a 1 ms envelope
    (raw and fast-rise) of every disc and note when the ringing died. Returns a line that
    cancelled it, else None."""
    pre, post = _sizes()
    n = pre + post
    thr = int(cfg["thr_mv"] / MV_PER_COUNT + 0.5)
    rearm_lvl = thr * dcfg["rearm_pct"] // 100
    max_gap = int(dcfg["gap_ms"] * FS_AGG) // 1000
    quiet_need = int(dcfg["quiet_ms"])
    min_gap = int(dcfg["min_gap_ms"] * FS_AGG) // 1000
    nb = int(cfg["pre_ms"] + dcfg["env_ms"] + 0.5)          # 1 ms blocks from the snapshot start
    _dbl_alloc(n, nb)
    for q in (tprm, eprm):
        q[6] = HP_W * thr
        q[7] = HP_W
        q[8] = HP_LAG
        q[9] = RING
        q[22] = HP_RUN
    f0 = freq()
    gc.collect()
    gc.disable()
    try:
        freq(DBL_FREQ)
        t_start = _start()
        last = 0
        total = 0
        shifted = 0

        # 1. fill the pre-trigger window (+ 2 ms for the fast-rise filter) and take the baseline
        while total < pre + HP_LAG:
            cur = _wpos()
            total += (cur - last) % RING
            last = cur
        b0 = min(300, pre // 2) // 3 * 3
        prm[0] = b0
        prm[1] = pre
        prm[2] = 0
        _vsums(buf_addr, prm_addr)
        per = (pre - b0) // 3
        base = (prm[3] / per, prm[4] / per, prm[5] / per)
        for q in (tprm, eprm):
            q[10] = int(base[0] + 0.5)
            q[11] = int(base[1] + 0.5)
            q[12] = int(base[2] + 0.5)
        _say("ARMED %.1f %.1f %.1f" % base)

        # 2. wait for tap 1 (cancellable): first fast rise above the threshold
        scan_from = pre + HP_LAG
        _hp_init(tprm, scan_from)
        k = 0
        while True:
            cur = _wpos()
            total += (cur - last) % RING
            last = cur
            m = total - scan_from
            if m > 0:
                if m > RING - MARGIN:                         # fell far behind: restart the filter
                    scan_from = total - 3000
                    _hp_init(tprm, scan_from)
                    m = 3000
                o = _hp_run(tprm, scan_from, m, 0, m)
                if o >= 0:
                    t1 = scan_from + o
                    break
                scan_from += m
            k += 1
            if gl[0]:
                _glow_tick()                          # voice glow animates only while waiting for tap 1
            if k >= 50:
                k = 0
                for _ in poll.ipoll(0):
                    sys.stdin.buffer.readinto(gb1)    # one byte: glow characters don't cancel (cap-2.0)
                    c = gb1[0]
                    if c == 126 or 97 <= c <= 112:
                        _glow_byte(c)
                        break
                    if c == 10 or c == 13:
                        break
                    line = chr(c) + sys.stdin.readline()
                    _adc_stop()
                    _dma_stop()
                    _fifo_drain()
                    _say("CANCELLED")
                    return line
                if total > 300000000:
                    sh = (scan_from // RING - 1) * RING
                    total -= sh
                    scan_from -= sh
                    shifted += sh

        # 3. after tap 1: snapshot 1; then 1 ms blocks from the snapshot start: envelope,
        #    "ringing died", tap 2 (fast rise, min_gap..gap after tap 1), snapshot 2
        s1 = (t1 - pre) // 3 * 3
        env_next = s1
        _hp_init(eprm, s1)
        bi = 0
        quiet = 0
        rearm_at = -1
        t2 = -1
        s2 = -1
        got1 = False
        got2 = False
        overrun = 0
        max_lag = 0
        det_from = t1 + min_gap
        gap_end = t1 + max_gap + 1                            # tap 2 must cross before this
        while True:
            cur = _wpos()
            total += (cur - last) % RING
            last = cur
            if not got1 and total >= s1 + n:
                if total - s1 > RING - MARGIN:
                    overrun = 1
                _copy_out(snap1, s1, n)
                got1 = True
            while bi < nb and total >= env_next + ENV_BLOCK:
                lg = total - env_next
                if lg > max_lag:
                    max_lag = lg
                if lg > RING - MARGIN:
                    overrun = 1
                dlo = 0
                dhi = 0
                if t2 < 0:
                    dlo = det_from - env_next
                    if dlo < 0:
                        dlo = 0
                    dhi = gap_end - env_next
                    if dhi > ENV_BLOCK:
                        dhi = ENV_BLOCK
                    if dhi < dlo:
                        dhi = dlo
                for j in (13, 14, 15, 16, 17, 18):
                    eprm[j] = 0
                o = _hp_run(eprm, env_next, ENV_BLOCK, dlo, dhi)
                if o >= 0:
                    t2 = env_next + o
                    s2 = (t2 - pre) // 3 * 3
                j = ENV_PER * bi
                env[j] = eprm[13]
                env[j + 1] = eprm[14]
                env[j + 2] = eprm[15]
                env[j + 3] = eprm[16] // HP_W
                env[j + 4] = eprm[17] // HP_W
                env[j + 5] = eprm[18] // HP_W
                if rearm_at < 0 and env_next >= t1:           # report only: when the ringing died
                    mx = eprm[13]
                    if eprm[14] > mx:
                        mx = eprm[14]
                    if eprm[15] > mx:
                        mx = eprm[15]
                    if mx < rearm_lvl:
                        quiet += 1
                        if quiet >= quiet_need:
                            rearm_at = env_next + ENV_BLOCK
                    else:
                        quiet = 0
                bi += 1
                env_next += ENV_BLOCK
            if t2 >= 0 and not got2 and total >= s2 + n:
                if total - s2 > RING - MARGIN:
                    overrun = 1
                _copy_out(snap2, s2, n)
                got2 = True
            if got1 and bi >= nb and (t2 < 0 or got2):
                break
        over = 1 if (mem32[ADC_FCS] & FCS_OVER) else 0
        _adc_stop()
        time.sleep_us(50)
        cur = _wpos()
        total += (cur - last) % RING
        last = cur
        elapsed = time.ticks_diff(time.ticks_us(), t_start)
        _dma_stop()
        _fifo_drain()
    finally:
        freq(f0)
        gc.enable()

    # 4. send
    cks1 = _vsum(uctypes.addressof(snap1), 0, n)
    cks2 = 0
    if t2 >= 0:
        cks2 = _vsum(uctypes.addressof(snap2), 0, n)
    ne = ENV_PER * nb
    cke = 0
    for j in range(ne):
        cke += env[j]
    _say("DCAP %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d" % (
        n, t1 - s1, (t2 - s2) if t2 >= 0 else -1, (t2 - t1) if t2 >= 0 else -1,
        (rearm_at - t1) if rearm_at >= 0 else -1, nb, over, overrun,
        cks1, cks2, cke, total + shifted, elapsed, ENV_PER, max_lag))
    out.write(memoryview(snap1)[0: 2 * n])
    if t2 >= 0:
        out.write(memoryview(snap2)[0: 2 * n])
    out.write(memoryview(env)[0: ne])
    _say("END")
    return None


def _dcfg_line():
    return "DCFG %g %g %g %g %g" % (dcfg["gap_ms"], dcfg["rearm_pct"], dcfg["env_ms"], dcfg["quiet_ms"],
                                    dcfg["min_gap_ms"])


# ---- diagnostics -----------------------------------------------------------------------
def _diag(ms):
    """Run the capture engine for <ms> ms with no trigger. Reports DMA/ADC register
    snapshots for the first 200 ms, the total sample count and rate, and the max
    |deviation| each channel saw (tap during the run)."""
    regs = DMA_BASE + 0x40 * ch_data.channel
    cregs = DMA_BASE + 0x40 * ch_ctl.channel
    _say("DIAG channels data=%d ctl=%d buf=0x%08x reload_to=0x%08x"
         % (ch_data.channel, ch_ctl.channel, buf_addr, regs + DMA_AL2_WRITE_ADDR_TRIG))
    _say("DIAG live t_ms total_samples fifo_over | max_dev_mV_in_window A B C")
    omax = [0, 0, 0]
    gc.collect()
    gc.disable()
    try:
        t0 = _start()
        last = 0
        total = 0
        next_snap = 0
        based = False
        scanned = 0
        while True:
            if anim[0]:
                _led_tick()
            now = time.ticks_diff(time.ticks_us(), t0)
            cur = _wpos()
            total += (cur - last) % RING
            last = cur
            if now >= next_snap:
                # streamed immediately, so a lock-up still shows when it happened;
                # window max |deviation| per channel, then reset -> one row per 250 ms
                for j in range(3):
                    if mprm[8 + j] > omax[j]:
                        omax[j] = mprm[8 + j]
                _say("DIAG live %5d %8d %d | %5.0f %5.0f %5.0f" % (
                    now // 1000, total, (mem32[ADC_FCS] >> 11) & 1,
                    mprm[8] * MV_PER_COUNT, mprm[9] * MV_PER_COUNT, mprm[10] * MV_PER_COUNT))
                mprm[8] = mprm[9] = mprm[10] = 0
                next_snap += 250000
            if not based and total >= 1500:
                mprm[0] = 300
                mprm[1] = 1500
                mprm[2] = 0
                _vsums(buf_addr, mprm_addr)
                mprm[3] = (mprm[3] + 200) // 400
                mprm[4] = (mprm[4] + 200) // 400
                mprm[5] = (mprm[5] + 200) // 400
                mprm[8] = mprm[9] = mprm[10] = 0
                scanned = 1500
                based = True
            if based and total > scanned:
                a = scanned
                n = total - scanned
                if n > RING - 3000:              # fell behind: skip ahead (counts only)
                    a = total - (RING - 3000)
                    n = RING - 3000
                while n > 0:
                    ra = a % RING
                    seg = min(n, RING - ra)
                    mprm[0] = ra
                    mprm[1] = ra + seg
                    mprm[2] = a % 3
                    _vmaxdev(buf_addr, mprm_addr)
                    a += seg
                    n -= seg
                scanned = total
            if now >= ms * 1000:
                break
        over = (mem32[ADC_FCS] >> 11) & 1
        _adc_stop()
        _dma_stop()
        _fifo_drain()
    finally:
        gc.enable()
    _say("DIAG total=%d elapsed_us=%d rate=%.0f fifo_over=%d" % (total, now, total * 1e6 / now, over))
    _say("DIAG stop abort_us=%d intr_seen=0x%x abort_timed_out=%d" % last_stop)
    if based:
        for j in range(3):
            if mprm[8 + j] > omax[j]:
                omax[j] = mprm[8 + j]
        _say("DIAG base_counts %d %d %d" % (mprm[3], mprm[4], mprm[5]))
        _say("DIAG maxdev_mV %.0f %.0f %.0f" % (omax[0] * MV_PER_COUNT, omax[1] * MV_PER_COUNT,
                                                 omax[2] * MV_PER_COUNT))
    if anim[0]:
        _say("DIAG led_frames %d" % anim[9])
    _say("DIAG done")


def _snap():
    """Free-run the capture engine (no trigger) until the whole ring has been refilled,
    stop, and send the raw ring (cap-1.5). An active LED SWEEP keeps running meanwhile."""
    gc.collect()
    gc.disable()
    try:
        t0 = _start()
        last = 0
        total = 0
        while total < RING + 3000:
            if anim[0]:
                _led_tick()
            cur = _wpos()
            total += (cur - last) % RING
            last = cur
        _adc_stop()
        _dma_stop()
        w = _wpos() % RING
        el = time.ticks_diff(time.ticks_us(), t0)
        over = (mem32[ADC_FCS] >> 11) & 1
        _fifo_drain()
        cks = _vsum(buf_addr, 0, RING)
    finally:
        gc.enable()
    _say("SNAP %d %d %d %d %d" % (RING, w, over, cks, el))
    out.write(memoryview(buf)[0: 2 * RING])
    _say("END")


# ---- command loop ----------------------------------------------------------------------
def _handle(line, poll):
    parts = line.split()
    if not parts:
        return True, None
    cmd = parts[0].upper()
    if cmd == "PING":
        _say("PONG " + VERSION)
    elif cmd in ("GET",):
        _say(_cfg_line())
    elif cmd == "CFG":
        pre_ms, post_ms, thr_mv = float(parts[1]), float(parts[2]), float(parts[3])
        old = dict(cfg)
        cfg["pre_ms"], cfg["post_ms"], cfg["thr_mv"] = pre_ms, post_ms, thr_mv
        pre, post = _sizes()
        if pre < 600 or post < 600 or pre + post > RING - MARGIN or not (5 <= thr_mv <= 1600):
            cfg.update(old)
            _say("ERR CFG out of range (pre,post >= 1.2 ms; pre+post <= %.1f ms; 5 <= thr <= 1600 mV)"
                 % ((RING - MARGIN) * 1000 / FS_AGG))
        else:
            _say(_cfg_line())
    elif cmd == "ARM":
        return True, _arm(poll)
    elif cmd == "DCFG":
        g, r, e, q = float(parts[1]), float(parts[2]), float(parts[3]), float(parts[4])
        mg = float(parts[5]) if len(parts) > 5 else dcfg["min_gap_ms"]
        pre, post = _sizes()
        if not (20 <= g <= 1000 and 10 <= r <= 100 and 1 <= q <= 50 and e <= 1000 and 0 <= mg < g
                and e >= g + cfg["post_ms"] + 10 and pre + post <= DBL_MAX_N):
            _say("ERR DCFG out of range (20 <= gap <= 1000 ms; 0 <= min_gap < gap; 10 <= rearm <= 100 %%; "
                 "1 <= quiet <= 50 ms; gap + post + 10 <= env <= 1000 ms; CFG pre + post <= %.0f ms)"
                 % (DBL_MAX_N * 1000 / FS_AGG))
        else:
            dcfg["gap_ms"], dcfg["rearm_pct"], dcfg["env_ms"], dcfg["quiet_ms"] = g, int(r), e, q
            dcfg["min_gap_ms"] = mg
            _say(_dcfg_line())
    elif cmd == "DARM":
        pre, post = _sizes()
        if pre + post > DBL_MAX_N or dcfg["env_ms"] < dcfg["gap_ms"] + cfg["post_ms"] + 10:
            _say("ERR DARM: send CFG with pre + post <= %.0f ms and a matching DCFG first"
                 % (DBL_MAX_N * 1000 / FS_AGG))
        else:
            return True, _darm(poll)
    elif cmd == "MEM":
        gc.collect()
        _say("MEM %d %d" % (gc.mem_free(), gc.mem_alloc()))
    elif cmd == "DIAG":
        _diag(int(parts[1]) if len(parts) > 1 else 5000)
    elif cmd == "SNAP":
        _snap()
    elif cmd == "LED":
        _led_cmd(parts)
    elif cmd == "C":
        pass                                    # late cancel after a capture: ignore
    elif cmd == "Q":
        _say("BYE")
        return False, None
    else:
        _say("ERR unknown command " + cmd)
    return True, None


def run():
    global buf, buf_addr, ch_data, ch_ctl, led, led_addr, snap1, snap2, env
    for p in (26, 27, 28):
        ADC(Pin(p))                             # analogue input, digital off, no pulls
    gc.collect()
    buf = bytearray(RING * 2)
    buf_addr = uctypes.addressof(buf)
    # cap-1.7a: double-tap buffers made once, at their largest size, while the heap is still in one
    # piece (T068: making env later from a temporary list failed - no free 11 KB block, heap fragmented)
    snap1 = bytearray(2 * DBL_MAX_N)
    snap2 = bytearray(2 * DBL_MAX_N)
    env = array.array("H", [0] * (ENV_PER * 1030))  # pre <= 29 ms + envelope <= 1000 ms
    gc.collect()
    ch_data = rp2.DMA()
    ch_ctl = rp2.DMA()
    poll = select.poll()
    poll.register(sys.stdin, select.POLLIN)
    led = neopixel.NeoPixel(Pin(LED_PIN), LED_N)
    led_addr = uctypes.addressof(led.buf)
    _led_off()
    _say("READY %s fs=%d ring=%d | %s" % (VERSION, FS_AGG, RING, sys.version))
    try:
        going = True
        pending = None
        while going:
            line = pending if pending is not None else sys.stdin.readline()
            pending = None
            line = _glow_strip(line)
            try:
                going, pending = _handle(line.strip(), poll)
            except Exception as e:
                gc.enable()
                _say("ERR %s" % repr(e))
    finally:
        try:
            _adc_stop()
            _dma_stop()
            _fifo_drain()
        except Exception:
            pass
        try:
            _led_off()
        except Exception:
            pass
        mem32[ADC_FCS] = 0
        mem32[ADC_CS] = CS_EN                   # normal single-shot ADC again
        ch_data.close()
        ch_ctl.close()
        buf = None
        gc.collect()

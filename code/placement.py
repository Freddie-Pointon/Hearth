"""placement.py - one command per puck placement for the orientation/position data set (10 Dec 2026).

    py C:\\IoT\\code\\placement.py --rot 0 --pos centre
    py C:\\IoT\\code\\placement.py --rot 45 --pos edge1 --start 180
    py C:\\IoT\\code\\placement.py --rot 90 --pos centre --dry      (only print the tap order)

Blocks for tap.py in double-tap mode: 12 spots every 30 deg (0 = towards disc A, anticlockwise from
above) x two distances (12 cm on the template mark, and "far" = roughly 20-30 cm along the same line)
x two tools (knuckle, finger).

Order (default --order sweep): go round the circle anticlockwise, one angle at a time, starting at
--start (default 0). At each angle: knuckle near, finger near, knuckle far, finger far.
--order random shuffles all blocks instead.

Each block = one double tap per strength, in the fixed order given by --strengths (default "smh":
SOFT, then MEDIUM, then HARD; "mh" = medium, hard). Tag strength=<letters>; the analysis reads the
strength from the order within the block.
Default: 12 angles x 4 blocks x 3 = 144 double taps per placement.

Tags on every block: angle, dist (12 or far), tool, strength, side, chA/chB/chC, load, rot, pos,
place, order.
  rot   = how far the frame + template are turned on the table (deg, anticlockwise from above),
          relative to the first centre placement of the day
  pos   = where the puck sits on the table (free text, e.g. centre, edge1, corner2)
  place = pos + rot, the group used for leave-one-placement-out scoring
Test name: place_<pos>_rot<rot>. Config defaults to C18 (F1 on A, F3 on B, F2 on C).
Trigger 30 mV (needed for soft finger taps); 2nd tap only counted from 150 ms after tap 1, because
at 30 mV the ringing of tap 1 triggered a false 2nd tap at ~100 ms in 10/12 events (T088).

During the run tap.py prints each block's tags before it arms: read angle, dist and tool there.
Any key pauses (Enter = carry on, s = skip rest of block, q = stop).
"""
from __future__ import annotations

import argparse
import random
import subprocess
import sys
from pathlib import Path

CODE_DIR = Path(__file__).resolve().parent
FIXED = "side=10 chA=F1 chB=F3 chC=F2 load=frame500"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rot", type=int, required=True, help="turn of frame+template on the table, deg")
    ap.add_argument("--pos", required=True, help="position on the table, e.g. centre, edge1, corner1")
    ap.add_argument("--dists", nargs="+", default=["12", "far"], help="distances (default: 12 far)")
    ap.add_argument("--tools", nargs="+", default=["knuckle", "finger"], help="default: knuckle finger")
    ap.add_argument("--step", type=int, default=30, help="angle step in deg (default 30)")
    ap.add_argument("--strengths", default="smh", help='taps per block in order: s/m/h (default "smh")')
    ap.add_argument("--order", choices=["sweep", "random"], default="sweep")
    ap.add_argument("--start", type=int, default=0, help="sweep: first angle (default 0)")
    ap.add_argument("--seed", type=int, default=None, help="random order: shuffle seed")
    ap.add_argument("--thr", type=float, default=30)
    ap.add_argument("--min-gap", type=float, default=150,
                    help="ms before a 2nd tap may count (default 150; T088 at 100 ms caught ringing)")
    ap.add_argument("--sharp-gate", type=float, default=0,
                    help="reject footsteps: tap 1 needs this many mV above 2 kHz (pen taps: 50; 0 = off)")
    ap.add_argument("--config", default="C18")
    ap.add_argument("--tags", default="", help="extra tags for every block")
    ap.add_argument("--edge", type=int, nargs="*", default=[],
                    help="angles whose FAR spot is at the table edge (adds tag edge=1 to those far blocks)")
    ap.add_argument("--dry", action="store_true", help="print the block order and stop")
    a = ap.parse_args()

    pos = a.pos.strip().replace(" ", "_")
    place = f"{pos}_r{a.rot}"
    extra = f" {a.tags.strip()}" if a.tags.strip() else ""
    k = len(a.strengths)
    angles = [(a.start + i * a.step) % 360 for i in range(360 // a.step)]
    per_angle = [(d, t) for d in a.dists for t in a.tools]        # knuckle near, finger near, knuckle far, finger far
    edge = {x % 360 for x in a.edge}
    blocks = [f"angle={ang} dist={d} tool={t} strength={a.strengths} {FIXED} rot={a.rot} pos={pos} "
              f"place={place} order={a.order}{' edge=1' if d != '12' and ang in edge else ''}{extra}:{k}"
              for ang in angles for d, t in per_angle]
    note = f"sweep from {angles[0]} deg anticlockwise"
    if a.order == "random":
        seed = a.seed if a.seed is not None else random.randrange(10_000)
        random.Random(seed).shuffle(blocks)
        note = f"random order, seed {seed}"

    names = {"s": "soft", "m": "medium", "h": "hard"}
    order = ", then ".join(names.get(c, c) for c in a.strengths)
    print(f"Placement {place}: {len(blocks)} blocks x {k} ({order}) = {len(blocks) * k} double taps, {note}")
    if a.dry:
        for i, b in enumerate(blocks, 1):
            t = b.split()
            print(f"  {i:2d}. {t[0]:<11} {t[1]:<9} {t[2]}")
        return

    cmd = [sys.executable, str(CODE_DIR / "tap.py"), f"place_{pos}_rot{a.rot}", *blocks,
           "--double", "--thr", f"{a.thr:g}", "--min-gap", f"{a.min_gap:g}", "--config", a.config,
           "--sharp-gate", f"{a.sharp_gate:g}"]
    sys.exit(subprocess.call(cmd))


if __name__ == "__main__":
    main()

"""run_test.py - run one test end to end (research/WORKFLOW.md section 6).

    py C:\\IoT\\code\\run_test.py label_check             new test, next free ID (T001, T002, ...)
    py C:\\IoT\\code\\run_test.py label_check --scratch   practice run in research\\scratch (uses no ID)
    py C:\\IoT\\code\\run_test.py --reanalyse T001        re-run the analysis of an existing test
  options: --config C1   --thr 45   --pre 10   --post 40   --no-upload

The test type <name> must exist as code/analysis/<name>.py (PROTOCOL + analyse()).

How a test runs
    Each block: accept the suggested tags with Enter, then it arms automatically for the
    planned number of taps - you just tap once per "ARMED". Any key pauses.
    After each block: one optional question ("anything odd?"), then
        Enter = next block (or continue a paused block)   m = more taps in this block
        x     = flag a capture as bad                     q = finish the test
At the end the analysis runs, results.json + figures are written, and the "done T###"
message is copied to the clipboard - paste it into the chat.
"""
from __future__ import annotations

import argparse
import importlib
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

CODE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(CODE_DIR))

from analysis import common as cm                         # noqa: E402
from picolink import CHANNELS, PicoError, PicoLink        # noqa: E402

LINE = "-" * 78


# ---- small helpers ---------------------------------------------------------------------
def key_pressed() -> bool:
    try:
        import msvcrt
    except ImportError:
        return False
    if msvcrt.kbhit():
        msvcrt.getwch()
        return True
    return False


def now_hms() -> str:
    return datetime.now().strftime("%H:%M:%S")


def to_clipboard(text: str) -> bool:
    try:
        subprocess.run(["clip"], input=("\ufeff" + text).encode("utf-16-le"), check=True)
        return True
    except Exception:
        return False


def load_module(name: str):
    try:
        return importlib.import_module(f"analysis.{name}")
    except ModuleNotFoundError:
        known = sorted(p.stem for p in (CODE_DIR / "analysis").glob("*.py")
                       if p.stem not in ("__init__", "common"))
        sys.exit(f"Unknown test type '{name}'. Known: {', '.join(known) or '(none)'}")


class Observations:
    """observations.md (appended as we go) + a list for the clipboard message."""

    def __init__(self, path: Path, header: str):
        self.path = path
        self.items: list[str] = []
        if not path.exists():
            path.write_text(f"# Observations - {header}\n", encoding="utf-8")

    def _write(self, text: str):
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(text)

    def heading(self, text: str):
        self._write(f"\n## {text}\n")

    def add(self, text: str, short: str | None = None):
        self._write(f"- {now_hms()} {text}\n")
        self.items.append(short or text)


# ---- the done message --------------------------------------------------------------------
def done_message(test: dict, res: dict, obs: list[str]) -> str:
    ver = test["code_version"]
    if res.get("analysis_code_version") and res["analysis_code_version"] != ver:
        ver += f" (analysis {res['analysis_code_version']})"
    lines = [f"done {test['id']} {res.get('n_captures', 0)}",
             f"{test['name']} | config {test['config']} | code {ver} | {test['date']}",
             f"status: {res.get('status')} | {res.get('headline')}"]
    lines += res.get("summary_lines", [])
    lines.append("observations:")
    lines += [f"- {o}" for o in obs] or ["- (none)"]
    return "\n".join(lines)


def finish(test_dir: Path, test: dict, module, obs_items: list[str]) -> None:
    print(f"\n{LINE}\nAnalysing {test_dir.name} ...")
    res = module.analyse(test_dir)
    res = {"id": test["id"], "analysed": datetime.now().isoformat(timespec="seconds"),
           "analysis_code_version": cm.code_version(), **res}
    cm.write_json(test_dir / "results.json", res)
    print(f"   status: {res.get('status')}\n   {res.get('headline')}")
    for f in res.get("figures", []):
        print(f"   figure: {f['file']}")
    msg = done_message(test, res, obs_items)
    copied = to_clipboard(msg)
    print(f"\n{LINE}\n{msg}\n{LINE}")
    print("Copied to clipboard - paste it into the chat." if copied
          else "Could not copy to the clipboard - copy the text above into the chat.")


# ---- re-analyse an existing test --------------------------------------------------------------
def reanalyse(test_id: str) -> None:
    p = Path(test_id)
    test_dir = p if p.is_dir() else cm.find_test_dir(test_id)
    test = cm.read_json(test_dir / "test.json")
    module = load_module(test["name"])
    obs = []
    obs_path = test_dir / "observations.md"
    if obs_path.exists():
        obs = [l[2:].strip() for l in obs_path.read_text(encoding="utf-8").splitlines() if l.startswith("- ")]
    finish(test_dir, test, module, obs)


# ---- one live test ----------------------------------------------------------------------------
def run(args) -> None:
    module = load_module(args.name)
    P = module.PROTOCOL
    capcfg = dict(P.get("capture", {}))
    for k, v in (("thr_mv", args.thr), ("pre_ms", args.pre), ("post_ms", args.post)):
        if v is not None:
            capcfg[k] = v
    if cm.get_config(args.config) is None:
        print(f"WARNING: config {args.config} not found in {cm.REGISTER}")

    if args.scratch:
        test_id = "SCRATCH"
        test_dir = cm.SCRATCH / f"{datetime.now():%Y%m%d_%H%M%S}_{args.name}"
    else:
        test_id = cm.next_test_id()
        test_dir = cm.TESTS / f"{test_id}_{args.name}"
    (test_dir / "data").mkdir(parents=True, exist_ok=False)
    (test_dir / "figures").mkdir()

    test = {
        "id": test_id, "name": args.name, "title": P.get("title", args.name),
        "aim": P.get("aim", ""), "procedure": P.get("procedure", []),
        "pass_criteria": P.get("pass_criteria", []), "watch_for": P.get("watch_for", []),
        "config": args.config, "code_version": cm.code_version(),
        "date": datetime.now().strftime("%Y-%m-%d"), "started": datetime.now().isoformat(timespec="seconds"),
        "data_path": str(test_dir),
    }
    cm.write_json(test_dir / "test.json", test)

    blocks = P.get("blocks", [])
    per_default = int(P.get("taps_per_block") or 10)
    rearm = float(P.get("rearm_delay_s", 1.0))

    def block_spec(i: int):
        """blocks entries are 'tags' or ['tags', n_taps]."""
        b = blocks[i]
        return (b, per_default) if isinstance(b, str) else (b[0], int(b[1]))

    # protocol
    print(f"\n{LINE}\n{test_id}  {P.get('title', args.name)}   (config {args.config}, code {test['code_version']})")
    print(f"{LINE}\nAIM: {test['aim']}\n\nPROCEDURE:")
    for s in test["procedure"]:
        print(f"  - {s}")
    print("\nPASS CRITERIA:")
    for s in test["pass_criteria"]:
        print(f"  - {s}")
    print("\nWATCH FOR: " + "; ".join(test["watch_for"]))
    print("\nEach block arms automatically for its planned number of taps: tap once per ARMED. Any key pauses.")
    print(LINE)

    manifest = cm.Manifest(test_dir / "manifest.csv", getattr(module, "EXTRA_COLUMNS", []))
    obs = Observations(test_dir / "observations.md", f"{test_id} {args.name}")

    try:
        pico = PicoLink(upload=not args.no_upload)
    except PicoError as e:
        sys.exit(f"ERROR: {e}")

    st = {"capture_id": 0, "block_no": 0, "tags_text": "", "tags": {}, "in_block": 0, "per_block": per_default}
    try:
        cfg = pico.configure(capcfg.get("pre_ms", 10), capcfg.get("post_ms", 40), capcfg.get("thr_mv", 45))
        test["capture"] = {**cfg, "fs_per_channel": cfg["fs_agg"] / 3, "skew_us": 1e6 / cfg["fs_agg"]}
        test["firmware"] = pico.banner
        cm.write_json(test_dir / "test.json", test)
        print(f"capture: pre {cfg['pre_ms']:g} ms, post {cfg['post_ms']:g} ms, threshold {cfg['thr_mv']:g} mV, "
              f"{cfg['fs_agg'] / 3 / 1e3:.1f} kS/s per channel")

        def new_block():
            st["block_no"] += 1
            b = st["block_no"]
            suggestion, n_plan = block_spec(b - 1) if b - 1 < len(blocks) else (st["tags_text"], st["per_block"])
            s = input(f"\nBlock {b} tags [{suggestion}] (Enter = accept): ").strip()
            st["tags_text"] = s or suggestion
            st["tags"] = cm.parse_tags(st["tags_text"])
            st["in_block"] = 0
            st["per_block"] = n_plan
            obs.heading(f"Block {b} - {st['tags_text']} (started {now_hms()})")
            print(f"   block {b}: {st['tags_text']} - {n_plan} taps, tap once per ARMED")

        def end_block():
            b = st["block_no"]
            s = input(f"Anything odd in block {b}? (tape, cables, missed taps, knocks; Enter = nothing): ").strip()
            obs.heading(f"End of block {b} ({now_hms()})")
            if s:
                obs.add(s, f"block {b} ({st['tags_text']}): {s}")

        def capture_one() -> bool:
            pico.arm()
            print(f"   ARMED - tap now   (any key = pause)", end="", flush=True)
            cap = pico.wait_capture(cancel=key_pressed)
            if cap is None:
                print("\r   paused" + " " * 40)
                return False
            st["capture_id"] += 1
            st["in_block"] += 1
            cid = st["capture_id"]
            cm.save_capture(test_dir / "data" / f"cap_{cid:04d}.npz", cap, cid)
            m = cm.capture_metrics(cap.adc, cap.fs_per_channel, cap.skew_us, cap.trigger_index)
            flag, note = "", ""
            if cap.fifo_overflow or cap.ring_overrun:
                flag = "bad"
                note = "auto: " + ("FIFO overflow " if cap.fifo_overflow else "") + ("ring overrun" if cap.ring_overrun else "")
            row = {"capture_id": cid, "timestamp": cap.timestamp, "block": st["block_no"],
                   "tags": st["tags_text"], "flag": flag, "note": note,
                   "trigger_ch": CHANNELS[cap.trigger_channel],
                   "fifo_overflow": int(cap.fifo_overflow), "ring_overrun": int(cap.ring_overrun), **m}
            for k, v in st["tags"].items():
                row[cm.TAG_TO_COLUMN.get(k, k)] = v
            manifest.add(row)
            near = st["tags"].get("near", "").upper()
            mark = ("  OK" if m["first_ch"] == near else "  X ") if near in CHANNELS else ""
            if m["quality"] != "ok":
                mark = f"  -- excluded ({m['quality']}: desk was still moving - tap again)"
            pk = " ".join(f"{c} {m[f'peak_mV_{c}']:3.0f}" for c in CHANNELS)
            print(f"\r   {st['in_block']:2d}/{st['per_block']}  cap_{cid:04d}  first: {m['first_ch'] or '?'}{mark}"
                  f"   (peak {pk} mV)" + (f"  ** {note}" if note else "") + " " * 6)
            return True

        def take(n: int):
            for k in range(n):
                if not capture_one():
                    return
                if k < n - 1:
                    time.sleep(rearm)

        new_block()
        take(st["per_block"])
        while True:
            b = st["block_no"]
            remaining = st["per_block"] - st["in_block"]
            if remaining > 0:
                enter_does = f"continue block {b} ({remaining} taps left)"
            elif b < len(blocks):
                enter_does = f"next block ({block_spec(b)[0]})"
            else:
                enter_does = "finish the test"
            cmd = input(f"\nBlock {b}: {st['in_block']} taps.  Enter = {enter_does} | m = more taps | "
                        "x = flag a capture | q = finish > ").strip().lower()
            if cmd == "":
                if remaining > 0:
                    take(remaining)
                elif b < len(blocks):
                    end_block()
                    new_block()
                    take(st["per_block"])
                else:
                    end_block()
                    break
            elif cmd == "m" or cmd.isdigit():
                take(int(cmd) if cmd.isdigit() else 1)
            elif cmd == "x":
                s = input(f"   flag which capture? [{st['capture_id']}]: ").strip()
                cid = int(s) if s.isdigit() else st["capture_id"]
                why = input("   reason (optional): ").strip()
                r = manifest.update(cid, flag="bad")
                if r is None:
                    print(f"   no capture {cid}")
                else:
                    if why:
                        r["note"] = (r["note"] + "; " if r["note"] else "") + why
                        manifest.save()
                    obs.add(f"[cap_{cid:04d}] flagged bad" + (f": {why}" if why else ""),
                            f"cap_{cid:04d} flagged bad" + (f": {why}" if why else ""))
                    print(f"   cap_{cid:04d} flagged (kept, excluded from analysis)")
            elif cmd == "q":
                end_block()
                break

        s = input("Anything else about the whole test (setup, environment)? (Enter = nothing): ").strip()
        obs.heading(f"End of test ({now_hms()})")
        if s:
            obs.add(s, f"test: {s}")
    except KeyboardInterrupt:
        print(f"\nInterrupted - {st['capture_id']} captures are saved in {test_dir}.")
        print(f"Re-run the analysis later with:  py C:\\IoT\\code\\run_test.py --reanalyse "
              + (f'"{test_dir}"' if test_id == "SCRATCH" else test_id))
        return
    except PicoError as e:
        print(f"\nERROR: {e}\n{st['capture_id']} captures are saved in {test_dir}.")
        return
    finally:
        pico.close()
        test["finished"] = datetime.now().isoformat(timespec="seconds")
        test["n_captures"] = st["capture_id"]
        cm.write_json(test_dir / "test.json", test)

    if st["capture_id"] == 0:
        print("No captures - nothing to analyse.")
        return
    finish(test_dir, test, module, obs.items)


def main():
    ap = argparse.ArgumentParser(description="Run a Double Tap test end to end.")
    ap.add_argument("name", nargs="?", help="test type, e.g. label_check")
    ap.add_argument("--config", default=None, help="config ID (default: newest in setup_register.json)")
    ap.add_argument("--thr", type=float, help="trigger threshold (mV), overrides the protocol")
    ap.add_argument("--pre", type=float, help="pre-trigger ms")
    ap.add_argument("--post", type=float, help="post-trigger ms")
    ap.add_argument("--scratch", action="store_true", help="practice run in research\\scratch, no test ID")
    ap.add_argument("--no-upload", action="store_true", help="skip the firmware upload")
    ap.add_argument("--reanalyse", metavar="T###|folder", help="re-run the analysis of an existing test")
    args = ap.parse_args()
    if args.config is None:
        configs = cm.read_json(cm.REGISTER).get("configs", []) if cm.REGISTER.exists() else []
        args.config = configs[-1]["id"] if configs else "C1"
    if args.reanalyse:
        reanalyse(args.reanalyse)
    elif args.name:
        run(args)
    else:
        ap.print_help()


if __name__ == "__main__":
    main()

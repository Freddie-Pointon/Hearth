"""export_repo.py - build the public submission repository for DESE71003 (Hearth) from C:\\IoT.

    py C:\\IoT\\code\\export_repo.py                  build C:\\IoT\\submission_repo
    py C:\\IoT\\code\\export_repo.py --out D:\\repo    build somewhere else (folder must be called submission_repo,
                                                     or add --force)
    py C:\\IoT\\code\\export_repo.py --report-pdf "C:\\IoT\\report\\Hearth report.pdf"

The output folder is wiped and rebuilt on every run, except its .git folder, so it can be re-run after
the repository has been created. Nothing in C:\\IoT is changed.

What goes in (decided in the chat "GitHub repo for submission", Dec 2026):
    code/        C:\\IoT\\code as it is, minus _backup_* folders, __pycache__, phone_link/recordings
                 (voice recordings of other people; --phone-motion adds back just the motion CSVs) and
                 compiled firmware (*.mpy).
                 phone_link/logs and calibration.json are pseudonymised (below).
    research/    every T###_* folder from C:\\IoT\\Research and Research\\tests (T001/T002 move up next to
                 the rest, as analysis/common.py expects), setup_register.json, WORKFLOW.md and a README.
                 Left out: workbook.html, scratch/, PDFs, and all audio (*.wav etc.).
    hardware/    pin-out / wiring figures and README (from repo_src/hardware), cad/ STLs,
                 report/gain_stage_wiring.svg.
    report/      build_log.md (pseudonymised); the final report PDF if --report-pdf is given or
                 report/Hearth_report.pdf exists.
    README.md    from repo_src/README.template.md, with the test log generated from the test folders.
Never copied: HERD prior work (PS5 controller code, ohm-directions-log.md), lecture slides, SIOT_*.pdf,
Design_report.pdf, Finaltechreport.docx, Claude outputs, the report's .zip/.docx, repo_src itself.

Pseudonymisation: real names are read from repo_src/private_names.json (never copied). Every alias of a
person becomes that person's ID (U1, U2, ...; P1-P6 are already used for piezo discs) in file contents and file names, in phone_link/logs,
calibration.json, research/ and report/build_log.md. Aliases of 1-2 letters (e.g. "F") are only replaced
when they are a whole name field. JSON logs also lose their "ua" (browser user agent), "deviceId" /
"groupId" (browser device IDs) and any tunnel URL. A file is only rewritten if something in it changed.
T100's figures and tables show the phone owners' names, so they are regenerated from the pseudonymised
data with analysis/phone_imu_sweep.py (the audio is used for that and then deleted from the repo).

At the end it prints a report (also saved to repo_src/export_report.txt): size, big files, possible
secrets, any names left, missing files, config IDs not in the register.
"""
from __future__ import annotations

import argparse
import csv
import importlib
import io
import json
import os
import re
import shutil
import sys
import traceback
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]          # C:\IoT
AUDIO_EXT = {".wav", ".mp3", ".m4a", ".ogg", ".webm", ".flac", ".aac"}
TEXT_EXT = {".md", ".txt", ".csv", ".json", ".jsonl", ".tex", ".html", ".js", ".css", ".py", ".bat", ".svg"}
CODE_EXT = {".py", ".html", ".js", ".css", ".bat"}
NAME_KEYS = {"name", "phone", "selected", "to", "nearest", "best", "second", "strongest",
             "motion_pick", "mic_pick", "speaker", "who"}           # JSON keys / CSV columns that hold a name
NAME_DICTS = {"phones", "scores", "learned"}                          # JSON dicts keyed by phone name
DROP_KEYS = {"ua", "deviceId", "groupId"}
TUNNEL_RE = re.compile(r"https?://[A-Za-z0-9.-]*trycloudflare\.com\S*")
TEST_RE = re.compile(r"^T(\d{3})_")

FINAL_FILES = ["pico/capture.py", "picolink.py", "phone_link/server.py", "phone_link/puck_bridge.py",
               "phone_link/haptic_out.py", "phone_link/beats.py", "phone_link/static/phone.html",
               "phone_link/static/dashboard.html", "phone_link/static/haptic_dsp.js",
               "phone_link/static/hearth.css", "analysis/common.py", "analysis/angle.py",
               "analysis/double_tap.py", "plotstyle.py", "tap.py"]
TOOL_FILES = ["placement.py", "run_test.py", "live.py", "check_pico.py", "led_calibrate.py", "led_noise.py",
              "build_workbook.py", "start_session.bat", "phone_link/mic_test.py", "phone_link/static/mic.html",
              "pico/led_test.py", "analysis/phone_imu_sweep.py", "analysis/tap_model.py"]

PHASES = [
    (1, "Capture & front end", 1, 10,
     "Bringing up the Pico's burst-capture firmware and the piezo front end on a desk: channel labels, "
     "baseline, lead and disc swaps, and the first double-tap captures."),
    (2, "Tables & gain", 11, 23,
     "Two discs on heavier tables, with the x5.7 gain stage from T014 on: chasing channel B's noise and "
     "comparing soft, firm, finger and pen taps."),
    (3, "Mounting & coupling", 24, 55,
     "How each disc's mounting and load (tape, masses, legs, swapping and matching discs) changes its "
     "response and arrival times."),
    (4, "Learned direction model", 56, 65,
     "Three discs in a 10 cm triangle on printed legs, double-tap sweeps every 30 deg with pen, finger and "
     "knuckle, used to train and test a learned direction model."),
    (5, "LED ring & live loop", 66, 70,
     "Checking that the LED ring adds no noise to the discs, then running the live tap -> model -> LED loop."),
    (6, "Robustness & rig frame", 71, 93,
     "Remounting, turning and loading the rig, moving to the printed frame with new discs, and a placement "
     "data set at several orientations on one table."),
    (7, "Final table, pen TDOA", 94, 99,
     "Pen double taps on an MDF board scored with plain TDOA (no training), including the onset-picking "
     "changes and objects on the table."),
    (8, "Phones & gestures", 100, 103,
     "Whether phones on the table can feel a tap (to pick the speaker's phone), and whether a double tap "
     "on one of Hearth's own feet can be told apart from a table tap."),
    (9, "Other surfaces", 104, 108,
     "The same pen-tap TDOA test on an IKEA desk, an oak table and granite."),
]


# =====================================================================================================
class Report:
    def __init__(self):
        self.sections: dict[str, list[str]] = {}

    def add(self, section: str, line: str):
        self.sections.setdefault(section, []).append(line)

    def text(self) -> str:
        out = []
        for s, lines in self.sections.items():
            out.append(f"\n== {s} " + "=" * max(3, 70 - len(s)))
            out += [f"  {l}" for l in lines] if lines else ["  (nothing)"]
        return "\n".join(out)


R = Report()


# =====================================================================================================
class Pseudonymiser:
    def __init__(self, names_file: Path):
        cfg = json.loads(names_file.read_text(encoding="utf-8"))
        self.exact: dict[str, str] = {}             # every alias -> ID (used for whole name fields)
        longs: list[tuple[str, str]] = []
        for p in cfg["people"]:
            for a in p["aliases"]:
                self.exact[a] = p["id"]
                if len(a) >= 3:
                    longs.append((a, p["id"]))
        longs.sort(key=lambda x: -len(x[0]))
        self.long_map = dict(longs)
        self.flag_words = [a for a, _ in longs] + list(cfg.get("flag_only", []))
        # a name is a whole word: no letter before it and no lower-case letter after it, so a short alias
        # doesn't match inside a longer name, but "<name>_imu.csv" and "<name>'s" do. A space inside an
        # alias also matches "_" (file names such as "<first>_<last>_636f68_imu.csv").
        alt = "|".join(re.escape(a).replace(r"\ ", "[ _]") for a, _ in longs)
        self.rx = re.compile(r"(?<![A-Za-z])(" + alt + r")(?![a-z])")
        self.count = 0

    def text(self, s: str) -> str:
        new, n = self.rx.subn(lambda m: self.long_map[m.group(1).replace("_", " ")], s)
        self.count += n
        return new

    def whole(self, s: str) -> str:
        if s in self.exact:
            self.count += 1
            return self.exact[s]
        return self.text(s)

    def obj(self, o, key: str | None = None, parent: str | None = None):
        if isinstance(o, dict):
            out = {}
            for k, v in o.items():
                if k in DROP_KEYS:
                    self.count += 1
                    continue
                if isinstance(v, str) and TUNNEL_RE.search(v):
                    self.count += 1
                    continue                       # tunnel URLs: drop the field
                nk = self.whole(k) if key in NAME_DICTS else self.text(k)
                out[nk] = self.obj(v, k, key)
            return out
        if isinstance(o, list):
            return [self.obj(v, key, parent) for v in o]
        if isinstance(o, str):
            return self.whole(o) if key in NAME_KEYS else self.text(TUNNEL_RE.sub("<tunnel url removed>", o))
        return o


def _ensure_ascii(raw: str) -> bool:
    return all(ord(c) < 128 for c in raw)


def _json_indent(raw: str):
    m = re.match(r"\s*[\[{]\r?\n( +)", raw)
    return len(m.group(1)) if m else None


def pseudo_file(path: Path, ps: Pseudonymiser) -> bool:
    """Pseudonymise one file in place (repo copy). Returns True if it changed."""
    ext = path.suffix.lower()
    if ext not in TEXT_EXT or ext in CODE_EXT:
        return False
    raw = path.read_bytes()
    try:
        s = raw.decode("utf-8")
    except UnicodeDecodeError:
        R.add("Warnings", f"not UTF-8, names not checked: {path}")
        return False
    before = ps.count
    nl = "\r\n" if "\r\n" in s else "\n"
    try:
        if ext == ".jsonl":
            lines = []
            for line in s.splitlines():
                if not line.strip():
                    lines.append(line)
                    continue
                lines.append(json.dumps(ps.obj(json.loads(line)), ensure_ascii=_ensure_ascii(line)))
            new = nl.join(lines) + (nl if s.endswith(("\n", "\r\n")) else "")
            if new == s:
                return False
        elif ext == ".json":
            o = json.loads(s)
            no = ps.obj(o)
            if ps.count == before:
                return False
            new = json.dumps(no, indent=_json_indent(s), ensure_ascii=_ensure_ascii(s))
            if s.endswith("\n"):
                new += "\n"
        elif ext == ".csv":
            rows = list(csv.reader(io.StringIO(s, newline="")))
            if not rows:
                return False
            header = rows[0]
            name_cols = {i for i, h in enumerate(header) if h.strip() in NAME_KEYS}
            out_rows = [[ps.text(h) for h in header]]
            for r in rows[1:]:
                out_rows.append([ps.whole(c) if i in name_cols else ps.text(c) for i, c in enumerate(r)])
            if ps.count == before:
                return False
            buf = io.StringIO(newline="")
            csv.writer(buf, lineterminator=nl).writerows(out_rows)
            new = buf.getvalue()
        else:
            new = ps.text(TUNNEL_RE.sub("<tunnel url removed>", s))
            if new == s:
                return False
    except (json.JSONDecodeError, csv.Error) as e:
        R.add("Warnings", f"could not parse {path.name} ({e}); plain text replacement used")
        new = ps.text(s)
        if new == s:
            return False
    path.write_bytes(new.encode("utf-8"))
    return True


def pseudo_tree(top: Path, ps: Pseudonymiser) -> tuple[int, int]:
    """Pseudonymise every file under top, then rename files/folders whose names contain a name."""
    changed = renamed = 0
    for p in sorted(top.rglob("*")):
        if p.is_file() and pseudo_file(p, ps):
            changed += 1
    for p in sorted(top.rglob("*"), key=lambda x: -len(x.parts)):      # deepest first
        nn = ps.text(p.name)
        if nn != p.name:
            p.rename(p.with_name(nn))
            renamed += 1
    return changed, renamed


# =====================================================================================================
def wipe(out: Path):
    out.mkdir(parents=True, exist_ok=True)
    for c in out.iterdir():
        if c.name == ".git":
            continue
        if c.is_dir() and not c.is_symlink():
            shutil.rmtree(c)
        else:
            c.unlink()


def copy_tree(src: Path, dst: Path, skip_dir=lambda rel: False, skip_file=lambda rel: False) -> int:
    n = 0
    for dirpath, dirnames, filenames in os.walk(src):
        rel_dir = Path(dirpath).relative_to(src)
        dirnames[:] = [d for d in dirnames if not skip_dir((rel_dir / d).as_posix())]
        for f in filenames:
            rel = (rel_dir / f).as_posix()
            if skip_file(rel):
                continue
            (dst / rel_dir).mkdir(parents=True, exist_ok=True)
            shutil.copy2(Path(dirpath) / f, dst / rel)
            n += 1
    return n


def find_dir(parent: Path, name: str) -> Path | None:
    """Case-insensitive child lookup (Research vs research)."""
    if not parent.exists():
        return None
    for c in parent.iterdir():
        if c.is_dir() and c.name.lower() == name.lower():
            return c
    return None


# =====================================================================================================
def export_code(out: Path, ps: Pseudonymiser, phone_motion: bool):
    src = ROOT / "code"

    def skip_dir(rel: str) -> bool:
        name = rel.rsplit("/", 1)[-1]
        return (name.startswith("_backup_") or name in {"__pycache__", ".git", ".pytest_cache", ".vscode", ".idea"}
                or rel in {"phone_link/recordings", "phone_link/logs"})

    def skip_file(rel: str) -> bool:
        p = Path(rel)
        return (p.suffix.lower() in {".mpy", ".pyc"} | AUDIO_EXT or p.name.startswith(".env")
                or rel == "phone_link/calibration.json")

    n = copy_tree(src, out / "code", skip_dir, skip_file)
    R.add("Copied", f"code/: {n} files (backups, __pycache__, recordings, *.mpy left out)")

    logs = src / "phone_link" / "logs"
    if logs.exists():
        dst = out / "code" / "phone_link" / "logs"
        n = copy_tree(logs, dst, lambda r: r.rsplit("/", 1)[-1] == "__pycache__",
                      lambda r: Path(r).suffix.lower() in AUDIO_EXT)
        c, rn = pseudo_tree(dst, ps)
        R.add("Copied", f"code/phone_link/logs/: {n} files, {c} pseudonymised, {rn} renamed")
    rec = src / "phone_link" / "recordings"
    if phone_motion and rec.exists():
        dst = out / "code" / "phone_link" / "recordings"
        n = copy_tree(rec, dst, lambda r: r.rsplit("/", 1)[-1] == "__pycache__",
                      lambda r: not r.lower().endswith("_imu.csv"))
        c, rn = pseudo_tree(dst, ps)
        R.add("Copied", f"code/phone_link/recordings/: {n} phone motion files (*_imu.csv only, no audio), "
                        f"{c} pseudonymised, {rn} renamed")
    else:
        R.add("Left out on purpose", "code/phone_link/recordings/ (phone audio and motion; use --phone-motion "
                                     "to include the motion CSVs)")
    cal = src / "phone_link" / "calibration.json"
    if cal.exists():
        d = out / "code" / "phone_link" / "calibration.json"
        shutil.copy2(cal, d)
        R.add("Copied", f"calibration.json: pseudonymised={pseudo_file(d, ps)}")


def export_research(out: Path, ps: Pseudonymiser) -> list[Path]:
    res = find_dir(ROOT, "research")
    if res is None:
        R.add("MISSING", "C:\\IoT\\Research not found")
        return []
    dst = out / "research"
    dst.mkdir(parents=True, exist_ok=True)
    sources = [p for p in res.iterdir() if p.is_dir() and TEST_RE.match(p.name)]
    tests_dir = find_dir(res, "tests")
    if tests_dir:
        sources += [p for p in tests_dir.iterdir() if p.is_dir() and TEST_RE.match(p.name)]
    seen: dict[str, Path] = {}
    n = 0
    audio = [f for p in sources if not p.name.startswith("T100_") for f in p.rglob("*")
             if f.suffix.lower() in AUDIO_EXT]
    R.add("Left out on purpose", f"audio files in test folders other than T100: {len(audio)}"
          + (" (" + ", ".join(f.relative_to(res).as_posix() for f in audio[:8]) + ")" if audio else ""))
    for p in sorted(sources, key=lambda x: x.name):
        tid = p.name[:4]
        if tid in seen:
            R.add("PROBLEMS", f"{tid} exists twice: {seen[tid]} and {p} (both copied)")
        seen[tid] = p
        n += copy_tree(p, dst / p.name, lambda r: r.rsplit("/", 1)[-1] == "__pycache__",
                       lambda r: Path(r).suffix.lower() in AUDIO_EXT and not p.name.startswith("T100_"))
    for f in ("setup_register.json", "WORKFLOW.md"):
        if (res / f).exists():
            shutil.copy2(res / f, dst / f)
        else:
            R.add("MISSING", f"Research\\{f}")
    c, rn = pseudo_tree(dst, ps)
    R.add("Copied", f"research/: {len(sources)} test folders, {n} files; {c} files pseudonymised, {rn} renamed")
    left = sorted(x.name for x in res.iterdir() if not (x.is_dir() and TEST_RE.match(x.name))
                  and x.name.lower() not in {"tests", "setup_register.json", "workflow.md"})
    R.add("Left out on purpose", "Research\\: " + ", ".join(left))
    return sorted(dst.glob("T[0-9][0-9][0-9]_*"))


def regenerate_t100(out: Path):
    """T100's PNGs/CSVs/results.json carry the phone owners' names: remake them from the pseudonymised data."""
    hits = sorted((out / "research").glob("T100_*"))
    if not hits:
        return
    d = hits[0]
    made = ("mic_arrival.png", "response_vs_angle.png", "timing_example.png")
    try:
        old = json.loads((d / "results.json").read_text(encoding="utf-8"))
        os.environ.setdefault("MPLBACKEND", "Agg")
        sys.dont_write_bytecode = True                 # no __pycache__ inside the repo
        sys.path.insert(0, str(out / "code"))
        for m in [m for m in sys.modules if m == "analysis" or m.startswith("analysis.") or m == "plotstyle"]:
            del sys.modules[m]
        mod = importlib.import_module("analysis.phone_imu_sweep")
        new = mod.analyse(d)
        new = json.loads(json.dumps(new))
        diffs = compare(old, new)
        if diffs:
            R.add("PROBLEMS", f"T100 regenerated, but {len(diffs)} values differ from the original results.json:")
            for x in diffs[:10]:
                R.add("PROBLEMS", "    " + x)
        else:
            R.add("Checks", "T100: figures and tables regenerated with pseudonyms; results.json matches the original")
    except Exception as e:
        for f in made:
            (d / f).unlink(missing_ok=True)
        R.add("PROBLEMS", f"T100 could not be regenerated ({e!r}); its 3 figures were REMOVED because they show "
                          "real names. Fix the error and re-run.")
        R.add("PROBLEMS", "    " + traceback.format_exc().strip().splitlines()[-1])
    finally:
        if str(out / "code") in sys.path:
            sys.path.remove(str(out / "code"))
        for w in d.rglob("*"):
            if w.suffix.lower() in AUDIO_EXT:
                w.unlink()


def compare(a, b, path="") -> list[str]:
    if isinstance(a, dict) and isinstance(b, dict):
        out = []
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b:
                out.append(f"{path}/{k}: only in {'new' if k in b else 'original'}")
            else:
                out += compare(a[k], b[k], f"{path}/{k}")
        return out
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            return [f"{path}: length {len(a)} vs {len(b)}"]
        return [x for i, (u, v) in enumerate(zip(a, b)) for x in compare(u, v, f"{path}[{i}]")]
    if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
        return [] if (a == b or abs(a - b) <= 1e-9 * max(1, abs(a))) else [f"{path}: {a} vs {b}"]
    return [] if a == b else [f"{path}: {a!r} vs {b!r}"]


def export_hardware_report(out: Path, ps: Pseudonymiser, report_pdf: Path | None):
    src = ROOT / "repo_src"
    hw = out / "hardware"
    hw.mkdir(parents=True, exist_ok=True)
    n = 0
    if (src / "hardware").exists():
        n += copy_tree(src / "hardware", hw)
    if (src / "hardware_README.md").exists():
        shutil.copy2(src / "hardware_README.md", hw / "README.md")
    cad = ROOT / "cad"
    if cad.exists():
        n += copy_tree(cad, hw / "cad")
    else:
        R.add("MISSING", "C:\\IoT\\cad")
    gs = ROOT / "report" / "gain_stage_wiring.svg"
    if gs.exists():
        shutil.copy2(gs, hw / gs.name)
        n += 1
    R.add("Copied", f"hardware/: {n} files")

    rep = out / "report"
    rep.mkdir(parents=True, exist_ok=True)
    bl = ROOT / "report" / "build_log.md"
    if bl.exists():
        shutil.copy2(bl, rep / "build_log.md")
        R.add("Copied", f"report/build_log.md: pseudonymised={pseudo_file(rep / 'build_log.md', ps)}")
    else:
        R.add("MISSING", "report\\build_log.md")
    pdf = report_pdf or (ROOT / "report" / "Hearth_report.pdf")
    if pdf.exists():
        shutil.copy2(pdf, rep / "Hearth_report.pdf")
        R.add("Copied", f"report/Hearth_report.pdf from {pdf}")
    else:
        R.add("To do", f"final report PDF not added yet (looked for {pdf}); README links to report/Hearth_report.pdf")


# =====================================================================================================
def front_matter(p: Path) -> dict:
    if not p.exists():
        return {}
    s = p.read_text(encoding="utf-8", errors="replace")
    m = re.match(r"\s*---\s*\n(.*?)\n---", s, re.S)
    if not m:
        return {}
    d = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            d[k.strip()] = v.strip().strip('"').strip("'")
    return d


def info_fields(p: Path) -> dict:
    if not p.exists():
        return {}
    d = {}
    for line in p.read_text(encoding="utf-8", errors="replace").splitlines()[:40]:
        m = re.match(r"-\s*(date|setup|config):\s*(.+)", line.strip())
        if m and m.group(1) not in d:
            d[m.group(1)] = m.group(2).strip()
    return d


def test_row(d: Path) -> dict:
    fm = front_matter(d / "entry.md")
    info = info_fields(d / "info.md")
    tj = {}
    if (d / "test.json").exists():
        try:
            tj = json.loads((d / "test.json").read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            pass
    date = (fm.get("date") or info.get("date") or str(tj.get("date", "")))[:10]
    config = fm.get("config") or info.get("setup") or info.get("config") or str(tj.get("config", ""))
    m = re.match(r"(C\d+)", config or "")
    config = m.group(1) if m else "–"              # e.g. T081 "- (bench, discs loose)": no rig config
    data = d / "data"
    n = len(list(data.glob("cap_*.npz"))) + len(list(data.glob("evt_*.npz"))) if data.exists() else 0
    if n == 0 and (data / "taps.csv").exists():
        with open(data / "taps.csv", encoding="utf-8") as f:
            n = max(0, sum(1 for _ in f) - 1)
    title = fm.get("title") or f"`{d.name[5:]}`"
    return {"id": d.name[:4], "num": int(d.name[1:4]), "date": date or "–", "title": title.replace("|", "/"),
            "config": config, "captures": str(n) if n else "–", "folder": d.name,
            "entry": (d / "entry.md").exists(), "info": (d / "info.md").exists()}


def test_log(tests: list[Path]) -> tuple[str, list[dict]]:
    rows = [test_row(d) for d in tests]
    out = []
    used = set()
    for num, name, lo, hi, sentence in PHASES:
        sel = [r for r in rows if lo <= r["num"] <= hi]
        used |= {r["id"] for r in sel}
        out.append(f"### Phase {num} · {name} (T{lo:03d}–T{hi:03d})\n\n{sentence}\n")
        out.append("| ID | Date | Title | Config | Captures | Folder |\n|---|---|---|---|---|---|")
        for r in sel:
            out.append(f"| {r['id']} | {r['date']} | {r['title']} | {r['config']} | {r['captures']} | "
                       f"[{r['folder']}](research/{r['folder']}/) |")
        out.append("")
    rest = [r for r in rows if r["id"] not in used]
    if rest:
        R.add("PROBLEMS", "tests outside the 9 phases (listed under 'Other'): " + ", ".join(r["id"] for r in rest))
        out.append("### Other\n\n| ID | Date | Title | Config | Captures | Folder |\n|---|---|---|---|---|---|")
        out += [f"| {r['id']} | {r['date']} | {r['title']} | {r['config']} | {r['captures']} | "
                f"[{r['folder']}](research/{r['folder']}/) |" for r in rest]
        out.append("")
    n_entry = sum(r["entry"] for r in rows)
    out.append(f"Full write-ups exist for {n_entry} tests; the rest have an automatic summary (info.md) "
               "generated at capture time.")
    return "\n".join(out), rows


def config_table(register: Path, rows: list[dict]) -> tuple[str, set[str]]:
    try:
        cfgs = json.loads(register.read_text(encoding="utf-8"))["configs"]
    except Exception as e:
        R.add("PROBLEMS", f"could not read setup_register.json: {e!r}")
        return "(register missing)", set()
    lines = ["| Config | Date | Setup |", "|---|---|---|"]
    for c in cfgs:
        lines.append(f"| {c.get('id', '')} | {c.get('date', '')} | {str(c.get('name', '')).replace('|', '/')} |")
    ids = {c.get("id") for c in cfgs}
    miss = sorted({r["config"] for r in rows if r["config"] != "–"} - ids, key=lambda c: int(c[1:]))
    if miss:
        lines.append("\nNot in the register (described only in the `info.md` of the tests that used them): " + "; ".join(
            f"{c} ({', '.join(r['id'] for r in rows if r['config'] == c)})" for c in miss) + ".")
    return "\n".join(lines), ids


MOTION_NOTE = {
    True: "The phones' raw motion data from the phone-link sessions is included, in "
          "`code/phone_link/recordings/session_*/U#_<id>_imu.csv`; only the audio files were left out.",
    False: "The phones' raw motion data from the phone-link sessions is stored with the audio and is not "
           "included either. T100's motion data is included.",
}
MOTION_FORMAT = {
    True: "- `recordings/session_<start>/U#_<id>_imu.csv`: each phone's raw motion data for a session (Chrome "
          "`devicemotion`, about 60 Hz). Columns: `t_phone_ms` and `t_laptop_ms` (phone and laptop clocks), "
          "`ax`, `ay`, `az` (acceleration including gravity, m/s²), `lin_x`, `lin_y`, `lin_z` (without gravity), "
          "`rot_alpha`, `rot_beta`, `rot_gamma` (rotation rate, °/s) and `hp_mag` (size of the high-passed acceleration, worked out by the server). "
          "The server's `imu_start` events link each file to a phone.\n",
    False: "",
}


def write_readmes(out: Path, tests: list[Path], phone_motion: bool):
    src = ROOT / "repo_src"
    log, rows = test_log(tests)
    tpl = src / "README.template.md"
    if tpl.exists():
        s = (tpl.read_text(encoding="utf-8").replace("{{TEST_LOG}}", log)
             .replace("{{PHONE_MOTION_NOTE}}", MOTION_NOTE[phone_motion]))
        (out / "README.md").write_text(s, encoding="utf-8", newline="\n")
    else:
        R.add("MISSING", "repo_src\\README.template.md")
    table, ids = config_table(out / "research" / "setup_register.json", rows)
    tpl = src / "research_README.template.md"
    if tpl.exists():
        s = (tpl.read_text(encoding="utf-8").replace("{{CONFIG_TABLE}}", table)
             .replace("{{PHONE_MOTION_FORMAT}}", MOTION_FORMAT[phone_motion]))
        (out / "research" / "README.md").write_text(s, encoding="utf-8", newline="\n")
    else:
        R.add("MISSING", "repo_src\\research_README.template.md")
    for f, dst in (("gitignore.txt", ".gitignore"), ("requirements.txt", "requirements.txt")):
        if (src / f).exists():
            shutil.copy2(src / f, out / dst)
        else:
            R.add("MISSING", f"repo_src\\{f}")

    # checks on the tests
    nums = sorted(r["num"] for r in rows)
    if nums:
        gaps = sorted(set(range(1, nums[-1] + 1)) - set(nums))
        R.add("Checks", f"{len(rows)} tests, T001–T{nums[-1]:03d}; IDs missing: "
                        + (", ".join(f"T{g:03d}" for g in gaps) or "none"))
    R.add("Checks", f"{sum(r['entry'] for r in rows)} with entry.md; "
                    f"{sum(r['info'] and not r['entry'] for r in rows)} with info.md only; neither: "
                    + (", ".join(r["id"] for r in rows if not r["entry"] and not r["info"]) or "none"))
    used = {r["config"] for r in rows if r["config"] != "–"}
    miss = sorted(used - ids, key=lambda c: int(c[1:]) if c[1:].isdigit() else 999)
    if miss:
        R.add("PROBLEMS", "config IDs used by tests but not in setup_register.json: " + ", ".join(
            f"{c} ({', '.join(r['id'] for r in rows if r['config'] == c)})" for c in miss))
    nodate = [r["id"] for r in rows if r["date"] == "–"]
    if nodate:
        R.add("PROBLEMS", "tests with no date found: " + ", ".join(nodate))


# =====================================================================================================
SECRET_NAME = re.compile(r"(^\.env|\.pem$|\.key$|\.pfx$|\.p12$|^id_rsa|credential|secret)", re.I)
SECRET_TEXT = [
    ("private key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("GitHub token", re.compile(r"gh[pousr]_[A-Za-z0-9]{30,}")),
    ("API key (sk-...)", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}")),
    ("AWS key", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("assigned password/secret/key",
     re.compile(r"(?i)\b(password|passwd|secret|api[_-]?key|access[_-]?token)\b\s*[:=]\s*[\"'][^\"'\s]{6,}[\"']")),
    ("tunnel URL", TUNNEL_RE),
    ("email address", re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")),
]


def checks(out: Path, ps: Pseudonymiser):
    files = [p for p in out.rglob("*") if p.is_file() and ".git" not in p.relative_to(out).parts]
    total = sum(p.stat().st_size for p in files)
    R.add("Size", f"{len(files)} files, {total / 1e6:.1f} MB in total")
    by_top: dict[str, int] = {}
    for p in files:
        k = p.relative_to(out).parts[0]
        by_top[k] = by_top.get(k, 0) + p.stat().st_size
    for k, v in sorted(by_top.items(), key=lambda x: -x[1]):
        R.add("Size", f"  {k:<20} {v / 1e6:8.1f} MB")
    big = sorted((p for p in files if p.stat().st_size > 50e6), key=lambda p: -p.stat().st_size)
    for p in big:
        lvl = "PROBLEMS" if p.stat().st_size > 100e6 else "Warnings"
        R.add(lvl, f"{p.stat().st_size / 1e6:.0f} MB (GitHub limit 100 MB, warns above 50): {p.relative_to(out)}")
    R.add("Size", f"files over 50 MB: {len(big)}")
    R.add("Size", "largest: " + ", ".join(f"{p.relative_to(out).as_posix()} {p.stat().st_size / 1e6:.1f} MB"
                                          for p in sorted(files, key=lambda p: -p.stat().st_size)[:5]))

    audio = [p for p in files if p.suffix.lower() in AUDIO_EXT]
    for p in audio:
        R.add("PROBLEMS", f"audio file in the repo: {p.relative_to(out)}")

    flag_rx = re.compile(r"(?i)(?<![A-Za-z])(" + "|".join(re.escape(w) for w in ps.flag_words) + r")(?![a-z])")
    short_rx = re.compile(r'"(' + "|".join(sorted(NAME_KEYS)) + r')": "(' +
                          "|".join(re.escape(a) for a in ps.exact if len(a) < 3) + r')"') \
        if any(len(a) < 3 for a in ps.exact) else None
    code_hits = []
    for p in files:
        rel = p.relative_to(out).as_posix()
        if SECRET_NAME.search(p.name):
            R.add("PROBLEMS", f"possible secret file: {rel}")
        if p.suffix.lower() not in TEXT_EXT or p.stat().st_size > 20e6:
            continue
        s = p.read_text(encoding="utf-8", errors="replace")
        for label, rx in SECRET_TEXT:
            for m in rx.finditer(s):
                line = s.count("\n", 0, m.start()) + 1
                if label == "email address" and m.group(0).lower().endswith((".png", ".svg", ".js", ".css")):
                    continue
                R.add("Possible secrets / contact details", f"{label}: {rel}:{line}: {m.group(0)[:60]}")
        hits = [(s.count("\n", 0, m.start()) + 1, m.group(1)) for m in flag_rx.finditer(s)]
        if short_rx:
            hits += [(s.count("\n", 0, m.start()) + 1, m.group(0)) for m in short_rx.finditer(s)]
        if hits and rel != "README.md":
            msg = f"{rel}: {len(hits)} x, e.g. line {hits[0][0]} '{hits[0][1]}'"
            (code_hits if p.suffix.lower() in CODE_EXT else R.sections.setdefault("NAMES LEFT", [])).append(msg)
        for part in p.relative_to(out).parts:
            if flag_rx.search(part):
                R.add("NAMES LEFT", f"in a file/folder name: {rel}")
                break
    R.sections.setdefault("NAMES LEFT", [])
    for msg in code_hits:
        R.add("Names in source code (kept as written; check they are fine)", msg)

    # names inside .npz string fields
    try:
        import numpy as np
        bad = 0
        for p in files:
            if p.suffix.lower() == ".npz":
                with np.load(p, allow_pickle=False) as z:
                    for k in z.files:
                        a = z[k]
                        if a.dtype.kind == "U" and flag_rx.search(" ".join(map(str, a.ravel().tolist()))):
                            R.add("NAMES LEFT", f"{p.relative_to(out)}: field {k}")
                            bad += 1
        R.add("Checks", f".npz string fields checked for names ({bad} hits)")
    except Exception as e:
        R.add("Warnings", f".npz check skipped: {e!r}")

    for f in FINAL_FILES + TOOL_FILES:
        if not (out / "code" / f).exists():
            R.add("MISSING", f"code/{f}")
    for f in ["README.md", "requirements.txt", ".gitignore", "research/README.md", "research/setup_register.json",
              "hardware/README.md", "hardware/pinout_pico_mcp.svg", "hardware/channel_schematic.svg",
              "hardware/led_wiring.svg", "report/build_log.md"]:
        if not (out / f).exists():
            R.add("MISSING", f)
    if not list((out / "hardware" / "cad").rglob("*.stl")):
        R.add("MISSING", "hardware/cad/*.stl")
    for pat in ("PS5 controller code", "ohm-directions-log"):
        if any(pat.lower() in p.as_posix().lower() for p in files):
            R.add("PROBLEMS", f"HERD prior work found in the repo: {pat}")


# =====================================================================================================
def main():
    global ROOT
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", type=Path, default=None, help="output folder (default C:\\IoT\\submission_repo)")
    ap.add_argument("--root", type=Path, default=None, help="working folder to export (default: parent of code\\)")
    ap.add_argument("--report-pdf", type=Path, default=None, help="final report PDF to include")
    ap.add_argument("--force", action="store_true", help="allow an output folder not called submission_repo")
    ap.add_argument("--phone-motion", action="store_true",
                    help="include the phones' motion CSVs from phone_link/recordings (pseudonymised, no audio)")
    a = ap.parse_args()
    if a.root:
        ROOT = a.root.resolve()
    out = (a.out or ROOT / "submission_repo").resolve()
    if out.name != "submission_repo" and not a.force:
        sys.exit(f"Refusing to wipe {out}: the folder must be called submission_repo (or use --force).")
    if out == ROOT or out in ROOT.parents or (ROOT / "code") in [out, *out.parents]:
        sys.exit(f"Refusing: {out} overlaps the working folder.")
    names = ROOT / "repo_src" / "private_names.json"
    if not names.exists():
        sys.exit(f"Missing {names} (the real names to pseudonymise). Nothing done.")
    ps = Pseudonymiser(names)

    print(f"Building {out} from {ROOT} ...")
    wipe(out)
    export_code(out, ps, a.phone_motion)
    tests = export_research(out, ps)
    regenerate_t100(out)
    export_hardware_report(out, ps, a.report_pdf)
    write_readmes(out, tests, a.phone_motion)
    R.add("Pseudonymisation", f"{ps.count} replacements/removals in total "
                              f"({len({v for v in ps.exact.values()})} people)")
    checks(out, ps)
    R.add("Left out on purpose", "C:\\IoT\\: PS5 controller code, ohm-directions-log.md, Lecture slides, SIOT_*.pdf, "
                                 "Design_report.pdf, Finaltechreport.docx, Claude outputs, report .zip/.docx, repo_src")

    order = ["PROBLEMS", "NAMES LEFT", "MISSING", "Possible secrets / contact details",
             "Names in source code (kept as written; check they are fine)", "Warnings", "To do", "Copied",
             "Pseudonymisation", "Checks", "Size", "Left out on purpose"]
    R.sections = {k: R.sections[k] for k in order if k in R.sections} | \
                 {k: v for k, v in R.sections.items() if k not in order}
    head = f"export_repo.py report  {datetime.now():%Y-%m-%d %H:%M}  ->  {out}"
    text = head + R.text() + "\n"
    print(text)
    try:
        (ROOT / "repo_src" / "export_report.txt").write_text(text, encoding="utf-8")
        print(f"Report saved to {ROOT / 'repo_src' / 'export_report.txt'}")
    except OSError as e:
        print(f"(could not save the report: {e})")
    n_prob = len(R.sections.get("PROBLEMS", [])) + len(R.sections.get("NAMES LEFT", []))
    print("Done." if n_prob == 0 else f"Done, with {n_prob} item(s) under PROBLEMS / NAMES LEFT to look at.")


if __name__ == "__main__":
    main()

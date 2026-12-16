"""build_workbook.py - assemble research/workbook.html from the test folders.

    py C:\\IoT\\code\\build_workbook.py          build it (tap.py also does this after every test)
    py C:\\IoT\\code\\build_workbook.py --open   build it and open it in the browser

Inputs:  research/setups.md and every test folder research/T###_<name>/ :
         entry.md (written at "log session"), info.md (settings + automatic summary), *.png
Output:  research/workbook.html - one self-contained file (figures embedded, no internet needed,
         prints to PDF). Never edit it by hand: change the entry instead.

Tests without an entry.md are listed as "awaiting entry" with their automatic summary and plots.
An entry with `status: void` appears as one line in the index only.
"""
from __future__ import annotations

import argparse
import base64
import html
import http.server
import os
import re
import sys
import threading
import time
import webbrowser
from datetime import datetime
from pathlib import Path

CODE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(CODE_DIR))
from analysis import common as cm            # noqa: E402
import plotstyle as ps                       # noqa: E402

OUT = cm.RESEARCH / "workbook.html"
STATE = {"version": 0}
WATCH_NAMES = {"entry.md", "results.json", "test.json", "setup_register.json"}


# ---- tiny markdown -------------------------------------------------------------------------
def inline(s: str, base: Path | None = None) -> str:
    s = html.escape(s, quote=False)
    codes = []

    def keep(m):
        codes.append(m.group(1))
        return f"\x00{len(codes) - 1}\x00"

    s = re.sub(r"`([^`]+)`", keep, s)
    s = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", lambda m: img_tag(base, m.group(2), m.group(1)), s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![\*\w])\*(?!\s)(.+?)(?<!\s)\*(?!\*)", r"<em>\1</em>", s)
    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', s)
    s = re.sub(r"\x00(\d+)\x00", lambda m: f"<code>{codes[int(m.group(1))]}</code>", s)
    return s


def data_uri(path: Path) -> str | None:
    if not path.exists():
        return None
    mime = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".svg": "image/svg+xml"}
    return f"data:{mime.get(path.suffix.lower(), 'image/png')};base64," + base64.b64encode(path.read_bytes()).decode()


def img_tag(base: Path | None, src: str, alt: str) -> str:
    uri = data_uri(base / src) if base else None
    if uri is None:
        return f'<span class="missing">[missing figure: {html.escape(src)}]</span>'
    return f'<img src="{uri}" alt="{html.escape(alt)}">'


def figure(base: Path, src: str, caption: str) -> str:
    uri = data_uri(base / src)
    if uri is None:
        return f'<p class="missing">[missing figure: {html.escape(src)}]</p>'
    return (f'<figure><img src="{uri}" alt="{html.escape(caption)}" title="click to enlarge">'
            f'<figcaption>{inline(caption)}</figcaption></figure>')


def md_to_html(md: str, base: Path, shift: int = 1) -> str:
    md = re.sub(r"<!--.*?-->", "", md, flags=re.S)
    lines = md.splitlines()
    out = []
    i = 0
    is_block = lambda s: (not s or s.startswith(("#", "|", ">", "```")) or re.match(r"([-*]|\d+[.)])\s+", s)
                          or re.fullmatch(r"!\[[^\]]*\]\([^)]+\)", s))
    while i < len(lines):
        s = lines[i].strip()
        if not s:
            i += 1
            continue
        if s.startswith("```"):
            j = i + 1
            buf = []
            while j < len(lines) and not lines[j].strip().startswith("```"):
                buf.append(lines[j])
                j += 1
            out.append(f"<pre>{html.escape(chr(10).join(buf))}</pre>")
            i = j + 1
            continue
        m = re.match(r"(#{1,6})\s+(.*)", s)
        if m:
            lv = min(len(m.group(1)) + shift, 6)
            out.append(f"<h{lv}>{inline(m.group(2), base)}</h{lv}>")
            i += 1
            continue
        m = re.fullmatch(r"!\[([^\]]*)\]\(([^)]+)\)", s)
        if m:
            out.append(figure(base, m.group(2), m.group(1)))
            i += 1
            continue
        if s.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            head = None
            if len(rows) > 1 and all(re.fullmatch(r":?-{2,}:?", c) for c in rows[1] if c):
                head, rows = rows[0], rows[2:]
            t = ["<div class='tablewrap'><table>"]
            if head:
                t.append("<thead><tr>" + "".join(f"<th>{inline(c, base)}</th>" for c in head) + "</tr></thead>")
            t.append("<tbody>" + "".join("<tr>" + "".join(f"<td>{inline(c, base)}</td>" for c in r) + "</tr>"
                                         for r in rows) + "</tbody></table></div>")
            out.append("".join(t))
            continue
        if s.startswith(">"):
            buf = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                buf.append(lines[i].strip()[1:].strip())
                i += 1
            out.append(f"<blockquote>{inline(' '.join(buf), base)}</blockquote>")
            continue
        m = re.match(r"([-*]|\d+[.)])\s+", s)
        if m:
            ordered = m.group(1)[0].isdigit()
            items = []
            while i < len(lines):
                t = lines[i].strip()
                mm = re.match(r"([-*]|\d+[.)])\s+(.*)", t)
                if mm:
                    items.append(mm.group(2))
                elif t and lines[i].startswith((" ", "\t")) and items:
                    items[-1] += " " + t
                else:
                    break
                i += 1
            tag = "ol" if ordered else "ul"
            out.append(f"<{tag}>" + "".join(f"<li>{inline(x, base)}</li>" for x in items) + f"</{tag}>")
            continue
        buf = []
        while i < len(lines) and not is_block(lines[i].strip()):
            buf.append(lines[i].strip())
            i += 1
        if not buf:                     # safety: unknown block start, take one line as text
            buf.append(s)
            i += 1
        out.append(f"<p>{inline(' '.join(buf), base)}</p>")
    return "\n".join(out)


def split_front_matter(text: str) -> tuple[dict, str]:
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end > 0:
            meta = {}
            for line in text[3:end].splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    meta[k.strip()] = v.strip()
            return meta, text[end + 4:].lstrip("-\n")
    return {}, text


# ---- collect ------------------------------------------------------------------------------
def collect_tests() -> list[dict]:
    tests = []
    for d in sorted(cm.TESTS.glob("T[0-9][0-9][0-9]_*")):
        if not d.is_dir():
            continue
        t = {"dir": d, "id": d.name[:4], "name": d.name[5:]}
        tj = cm.read_json(d / "test.json") if (d / "test.json").exists() else {}
        rj = cm.read_json(d / "results.json") if (d / "results.json").exists() else {}
        meta, body = ({}, None)
        if (d / "entry.md").exists():
            meta, body = split_front_matter((d / "entry.md").read_text(encoding="utf-8"))
        t.update(test=tj, results=rj, meta=meta, body=body)
        t["title"] = meta.get("title") or tj.get("title") or t["name"]
        t["date"] = meta.get("date") or tj.get("date", "")
        t["config"] = meta.get("config") or tj.get("config", "")
        t["headline"] = meta.get("headline") or rj.get("headline", "")
        if body is not None:
            t["status"] = meta.get("status", "info")
        elif rj:
            t["status"] = "awaiting"
        else:
            t["status"] = "running"
        tests.append(t)
    return tests


# ---- render --------------------------------------------------------------------------------------
STATUS_LABEL = {"pass": "pass", "fail": "fail", "partial": "partial", "info": "info",
                "awaiting": "awaiting entry", "running": "in progress"}


def badge(status: str) -> str:
    s = status.lower()
    return f'<span class="badge b-{html.escape(s)}">{html.escape(STATUS_LABEL.get(s, s))}</span>'


def render_register() -> str:
    if not cm.REGISTER.exists():
        return "<p class='missing'>No setup_register.json yet.</p>"
    out = []
    for c in cm.read_json(cm.REGISTER).get("configs", []):
        rows = "".join(f"<tr><th>{html.escape(k.replace('_', ' '))}</th><td>{inline(str(v))}</td></tr>"
                       for k, v in c.items() if k not in ("id", "name", "date"))
        out.append(f"<div class='config' id='{html.escape(c.get('id', ''))}'><h3>{html.escape(c.get('id', ''))} - "
                   f"{html.escape(c.get('name', ''))} <span class='muted'>({html.escape(c.get('date', ''))})</span></h3>"
                   f"<div class='tablewrap'><table class='kv'>{rows}</table></div></div>")
    return "\n".join(out)


def render_test(t: dict) -> str:
    d = t["dir"]
    tj, rj = t["test"], t["results"]
    meta = [f"date {html.escape(t['date'])}", f"config <a href='#{html.escape(t['config'])}'>{html.escape(t['config'])}</a>"]
    if tj.get("code_version"):
        meta.append(f"code <code>{html.escape(tj['code_version'])}</code>")
    if rj.get("n_captures") is not None:
        meta.append(f"{rj['n_captures']} captures" + (f" ({rj.get('n_flagged', 0)} flagged)" if rj.get("n_flagged") else ""))
    head = (f"<section class='test' id='{t['id']}'><h2>{t['id']} - {html.escape(t['title'])} {badge(t['status'])}</h2>"
            f"<p class='meta'>{' &middot; '.join(meta)}</p>")
    if t["headline"]:
        head += f"<p class='headline'>{inline(t['headline'])}</p>"
    if t["body"] is not None:
        body = md_to_html(t["body"], d, shift=1)
    elif rj:
        body = (f"<p class='missing'>Awaiting entry - send <code>done {t['id']}</code> in the chat. "
                f"Preliminary results from results.json:</p>")
        if rj.get("summary_lines"):
            body += "<ul>" + "".join(f"<li>{inline(s)}</li>" for s in rj["summary_lines"]) + "</ul>"
        for f in rj.get("figures", []):
            body += figure(d, f["file"], f.get("caption", ""))
    else:
        body = "<p class='missing'>Test in progress (no results yet).</p>"
    files = [("folder", d), ("raw captures", d / "data"), ("manifest", d / "manifest.csv"),
             ("observations", d / "observations.md"), ("results", d / "results.json"),
             ("test settings", d / "test.json"), ("entry", d / "entry.md")]
    n_caps = len(list((d / "data").glob("cap_*.npz"))) if (d / "data").exists() else 0
    raw = "".join(f"<li>{label}: <code>{html.escape(str(p))}</code>"
                  + (f" ({n_caps} files)" if label == "raw captures" else "")
                  + ("" if p.exists() else " <span class='muted'>(not yet)</span>") + "</li>"
                  for label, p in files)
    return head + body + f"<details class='raw'><summary>Raw data paths</summary><ul>{raw}</ul></details></section>"


def render(tests: list[dict]) -> str:
    rows = "".join(
        f"<tr><td><a href='#{t['id']}'>{t['id']}</a></td><td>{html.escape(t['date'])}</td>"
        f"<td>{html.escape(t['title'])}</td><td>{html.escape(t['config'])}</td>"
        f"<td>{inline(t['headline'])}</td><td>{badge(t['status'])}</td></tr>" for t in tests)
    index = ("<div class='tablewrap'><table class='index'><thead><tr><th>ID</th><th>Date</th><th>Test</th>"
             f"<th>Config</th><th>Headline result</th><th>Status</th></tr></thead><tbody>{rows}</tbody></table></div>"
             if tests else "<p class='missing'>No tests yet.</p>")
    toc = ("<a href='#index'>Test index</a><a href='#setup'>Setup register</a>"
           + "".join(f"<a href='#{t['id']}' class='toc-test'>{t['id']} {html.escape(t['name'])}"
                     f"<span class='dot d-{t['status']}'></span></a>" for t in tests))
    built = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    return TEMPLATE.format(css=CSS, js=JS, toc=toc, index=index, register=render_register(),
                           tests="\n".join(render_test(t) for t in tests), built=built,
                           n=len(tests))


def build() -> int:
    tests = collect_tests()
    page = render(tests)
    tmp = OUT.with_suffix(".html.tmp")
    tmp.write_text(page, encoding="utf-8")
    os.replace(tmp, OUT)
    STATE["version"] += 1
    return len(tests)


# ---- page template ------------------------------------------------------------------------------
CSS = f"""
:root {{ --pink:{ps.PINK}; --pink-l:{ps.LIGHT_PINK}; --ink:{ps.CHARCOAL}; --grey:{ps.GREY}; --slate:{ps.SLATE};
        --line:#E3E3E8; --bg:#FFFFFF; --soft:#F7F5F7; }}
* {{ box-sizing:border-box; }}
html {{ scroll-padding-top:16px; }}
body {{ margin:0; font:15px/1.55 "Segoe UI", system-ui, -apple-system, Arial, sans-serif; color:var(--ink); background:var(--bg); }}
nav {{ position:fixed; top:0; left:0; bottom:0; width:220px; overflow-y:auto; padding:20px 14px;
       background:var(--soft); border-right:1px solid var(--line); }}
nav .brand {{ font-weight:700; font-size:16px; margin-bottom:2px; }}
nav .brand span {{ color:var(--pink); }}
nav .sub {{ font-size:12px; color:var(--slate); margin-bottom:16px; }}
nav a {{ display:flex; align-items:center; justify-content:space-between; padding:5px 8px; border-radius:6px;
         color:var(--ink); text-decoration:none; font-size:14px; }}
nav a:hover {{ background:#EFE6EC; }}
nav a.toc-test {{ font-family:Consolas, monospace; font-size:13px; }}
.dot {{ width:8px; height:8px; border-radius:50%; background:var(--grey); flex:none; }}
.d-pass {{ background:var(--pink); }} .d-fail {{ background:var(--ink); }} .d-partial {{ background:var(--pink-l); }}
.d-awaiting, .d-running {{ background:transparent; border:1.5px solid var(--grey); }}
main {{ margin-left:220px; padding:28px 40px 80px; max-width:1100px; }}
h1 {{ margin:0 0 4px; font-size:26px; }} h1 span {{ color:var(--pink); }}
h2 {{ font-size:21px; margin:0 0 4px; display:flex; align-items:center; gap:10px; flex-wrap:wrap; }}
h3 {{ font-size:17px; margin:22px 0 6px; border-bottom:2px solid var(--pink-l); padding-bottom:3px; }}
h4 {{ font-size:15px; margin:16px 0 4px; }}
.muted {{ color:var(--slate); font-weight:400; font-size:13px; }}
.top {{ color:var(--slate); font-size:13px; margin-bottom:22px; }}
.live {{ display:none; color:var(--pink); font-weight:600; }}
section {{ margin:0 0 34px; }}
section.test {{ border-top:3px solid var(--pink); padding-top:16px; }}
.meta {{ color:var(--slate); font-size:13px; margin:0 0 8px; }}
.headline {{ background:var(--soft); border-left:4px solid var(--pink); padding:8px 12px; margin:8px 0 6px; font-weight:600; }}
.badge {{ font-size:12px; font-weight:600; padding:2px 9px; border-radius:20px; border:1.5px solid var(--grey); color:var(--slate); }}
.b-pass {{ background:var(--pink); border-color:var(--pink); color:#fff; }}
.b-fail {{ background:var(--ink); border-color:var(--ink); color:#fff; }}
.b-partial {{ border-color:var(--pink); color:var(--pink); }}
.tablewrap {{ overflow-x:auto; margin:8px 0 12px; }}
table {{ border-collapse:collapse; font-size:14px; }}
th, td {{ border-bottom:1px solid var(--line); padding:5px 10px; text-align:left; vertical-align:top; }}
thead th {{ border-bottom:2px solid var(--ink); }}
table.kv th {{ color:var(--slate); font-weight:600; white-space:nowrap; text-transform:capitalize; }}
table.index td:first-child a {{ font-family:Consolas, monospace; color:var(--pink); font-weight:700; text-decoration:none; }}
.config {{ background:var(--soft); border-radius:10px; padding:4px 16px 8px; margin-bottom:14px; }}
figure {{ margin:14px 0; }}
figure img {{ max-width:100%; border:1px solid var(--line); border-radius:6px; cursor:zoom-in; }}
figcaption {{ font-size:13px; color:var(--slate); margin-top:4px; }}
code {{ font-family:Consolas, monospace; font-size:13px; background:var(--soft); padding:1px 4px; border-radius:4px; }}
pre {{ background:var(--soft); padding:10px; border-radius:6px; overflow-x:auto; font-size:13px; }}
blockquote {{ border-left:3px solid var(--grey); margin:8px 0; padding:2px 12px; color:var(--slate); }}
.missing {{ color:var(--slate); font-style:italic; }}
details.raw {{ margin-top:12px; font-size:13px; color:var(--slate); }}
details.raw summary {{ cursor:pointer; }}
a {{ color:var(--pink); }}
#lightbox {{ display:none; position:fixed; inset:0; background:rgba(20,20,24,.85); z-index:10; align-items:center;
             justify-content:center; cursor:zoom-out; }}
#lightbox.open {{ display:flex; }}
#lightbox img {{ max-width:95vw; max-height:95vh; background:#fff; border-radius:6px; }}
@media (max-width:800px) {{ nav {{ display:none; }} main {{ margin-left:0; padding:20px; }} }}
@media print {{ nav, .live, details.raw {{ display:none; }} main {{ margin:0; padding:0; max-width:none; }}
               section.test {{ break-before:page; }} figure img {{ cursor:default; }} }}
"""

JS = """
(function () {
  var KEY = 'dt-workbook-scroll';
  var y = sessionStorage.getItem(KEY);
  if (y !== null) { window.scrollTo(0, +y); sessionStorage.removeItem(KEY); }
  var box = document.getElementById('lightbox');
  document.addEventListener('click', function (e) {
    var img = e.target.closest('figure img');
    if (img) { box.querySelector('img').src = img.src; box.classList.add('open'); return; }
    if (e.target.closest('#lightbox')) box.classList.remove('open');
  });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') box.classList.remove('open'); });
  if (location.protocol.indexOf('http') !== 0) return;
  document.querySelector('.live').style.display = 'inline';
  var v = null;
  function poll() {
    fetch('/__version', { cache: 'no-store' }).then(function (r) { return r.ok ? r.text() : null; })
      .then(function (t) {
        if (t === null) return;
        if (v === null) v = t;
        else if (t !== v) { sessionStorage.setItem(KEY, String(window.scrollY)); location.reload(); return; }
        setTimeout(poll, 1500);
      }).catch(function () { setTimeout(poll, 5000); });
  }
  poll();
})();
"""

TEMPLATE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Double Tap - Test Workbook</title>
<style>{css}</style></head>
<body>
<nav><div class="brand">Double <span>Tap</span></div><div class="sub">Test workbook</div>{toc}</nav>
<main>
<h1>Double <span>Tap</span> - Test Workbook</h1>
<div class="top">DESE71003 / HERD IoT - double-tap puck &middot; {n} tests &middot; built {built}
 <span class="live">&middot; live (auto-refreshes)</span><br>Generated by code\\build_workbook.py - do not edit by hand.</div>
<section id="index"><h2>Test index</h2>{index}</section>
<section id="setup"><h2>Setup register</h2>{register}</section>
{tests}
</main>
<div id="lightbox"><img alt=""></div>
<script>{js}</script>
</body></html>
"""


# ---- watch mode ------------------------------------------------------------------------------------
class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=str(cm.RESEARCH), **kw)

    def do_GET(self):
        if self.path.startswith("/__version"):
            body = str(STATE["version"]).encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        super().do_GET()

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def log_message(self, *a):
        pass


def serve(port: int):
    for p in range(port, port + 6):
        try:
            srv = http.server.ThreadingHTTPServer(("127.0.0.1", p), Handler)
        except OSError:
            continue
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        return p
    return None


def watch(open_browser: bool, port: int):
    from watchdog.events import FileSystemEventHandler
    from watchdog.observers import Observer

    pending = {"t": None}

    class H(FileSystemEventHandler):
        def on_any_event(self, ev):
            if ev.is_directory:
                return
            p = Path(getattr(ev, "dest_path", "") or ev.src_path)
            if "scratch" in p.parts or p.name.startswith("workbook.html"):
                return
            if p.name in WATCH_NAMES or p.suffix.lower() == ".png":
                pending["t"] = time.time()

    n = build()
    port = serve(port)
    url = f"http://localhost:{port}/workbook.html" if port else OUT.as_uri()
    print(f"[{datetime.now():%H:%M:%S}] workbook built ({n} tests) -> {OUT}")
    print(f"Serving at {url}  (auto-refreshes). Leave this window open; Ctrl+C to stop.")
    if open_browser:
        webbrowser.open(url)
    obs = Observer()
    obs.schedule(H(), str(cm.RESEARCH), recursive=True)
    obs.start()
    try:
        while True:
            time.sleep(0.3)
            if pending["t"] and time.time() - pending["t"] > 1.0:
                pending["t"] = None
                try:
                    n = build()
                    print(f"[{datetime.now():%H:%M:%S}] rebuilt ({n} tests)")
                except Exception as e:
                    print(f"[{datetime.now():%H:%M:%S}] BUILD FAILED: {e!r} - previous workbook kept")
    except KeyboardInterrupt:
        pass
    finally:
        obs.stop()
        obs.join()


def main():
    ap = argparse.ArgumentParser(description="Build research/workbook.html")
    ap.add_argument("--watch", action="store_true", help="rebuild on change and serve with auto-refresh")
    ap.add_argument("--open", action="store_true", help="open the workbook in the browser")
    ap.add_argument("--port", type=int, default=8765)
    args = ap.parse_args()
    cm.TESTS.mkdir(parents=True, exist_ok=True)
    if args.watch:
        watch(args.open, args.port)
    else:
        n = build()
        print(f"workbook built ({n} tests) -> {OUT}")
        if args.open:
            webbrowser.open(OUT.as_uri())


if __name__ == "__main__":
    main()

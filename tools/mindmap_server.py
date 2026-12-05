"""Local server for the mind map: browse the vault and edit notes in place.

Start it from the vault root:  python3 tools/mindmap.py --serve

Every save follows the session protocol in CLAUDE.md, one step at a time, and
the page shows each step while it runs:

  pull  -> git pull --rebase --autostash (skipped quietly when offline)
  write -> the note, with `updated` set to today
  check -> tools/lint.py; a save that adds lint errors is rolled back
  build -> tools/build.py (INDEX.md, views/, mindmap.html)
  commit-> git commit -m "edit: <note title>"
  push  -> git push (on rejection: pull --rebase once, push again)

Only notes inside the knowledge layer can be written. The server listens on
127.0.0.1 only and refuses requests that do not come from its own page.
"""
import hashlib
import json
import re
import subprocess
import sys
import threading
import uuid
import webbrowser
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mindmap  # noqa: E402
from vault import KNOWLEDGE_DIRS, ROOT, parse_frontmatter  # noqa: E402

SAVE_LOCK = threading.Lock()  # one save pipeline at a time
JOBS = {}
UPDATED_RE = re.compile(r"^updated:.*$", re.M)


def sha(text: str) -> str:
    return hashlib.sha1(text.encode("utf-8")).hexdigest()


def run(*cmd, check=False):
    p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    if check and p.returncode:
        raise RuntimeError((p.stderr or p.stdout).strip().splitlines()[-1] if (p.stderr or p.stdout).strip() else " ".join(cmd))
    return p


def lint_errors() -> set:
    out = run(sys.executable, str(Path(__file__).resolve().parent / "lint.py")).stdout
    return {line for line in out.splitlines() if line.startswith("ERROR")}


def note_path(rel: str) -> Path:
    """Resolve a note path from the page and refuse anything outside the knowledge layer."""
    path = (ROOT / rel).resolve()
    inside = any(path.is_relative_to((ROOT / d).resolve()) for d in KNOWLEDGE_DIRS)
    if not inside or path.suffix != ".md" or not path.exists():
        raise ValueError(f"cannot edit {rel}")
    return path


def stamp_updated(text: str) -> str:
    meta, _ = parse_frontmatter(text)
    if "updated" in meta:
        return UPDATED_RE.sub(f"updated: {date.today().isoformat()}", text, count=1)
    return text


def save(job: dict, rel: str, content: str, base: str) -> None:
    def step(name):
        job["step"] = name

    try:
        with SAVE_LOCK:
            path = note_path(rel)
            step("pull")
            pulled = run("git", "pull", "--rebase", "--autostash")
            job["offline"] = pulled.returncode != 0
            current = path.read_text(encoding="utf-8")
            if base and sha(current) != base:
                job.update(done=True, ok=False, conflict=True, content=current, base=sha(current),
                           error="This note changed somewhere else. Your text is kept; review it and save again.")
                return
            content = stamp_updated(content.replace("\r\n", "\n"))
            if content == current:
                job.update(done=True, ok=True, unchanged=True, content=current, base=sha(current))
                return

            step("write")
            before = lint_errors()
            path.write_text(content, encoding="utf-8")

            step("check")
            new = sorted(lint_errors() - before)
            if new:
                path.write_text(current, encoding="utf-8")
                job.update(done=True, ok=False, error="Not saved: " + "; ".join(e.removeprefix("ERROR: ") for e in new[:3]))
                return

            step("build")
            run(sys.executable, str(Path(__file__).resolve().parent / "build.py"), check=True)

            step("commit")
            title = parse_frontmatter(content)[0].get("title") or path.stem
            run("git", "add", "-A", check=True)
            run("git", "commit", "-m", f"edit: update {title}", check=True)
            job["sha"] = run("git", "rev-parse", "--short", "HEAD").stdout.strip()

            step("push")
            pushed = run("git", "push")
            if pushed.returncode:
                run("git", "pull", "--rebase", "--autostash")
                pushed = run("git", "push")
            job.update(done=True, ok=True, pushed=pushed.returncode == 0, content=content, base=sha(content))
            if pushed.returncode:
                job["error"] = "Committed on this computer, but the push failed. It goes out with the next save."
    except Exception as e:  # report every failure to the page instead of dying
        job.update(done=True, ok=False, error=str(e))


class Handler(BaseHTTPRequestHandler):
    focus = "root"

    def log_message(self, *args):
        pass

    def send(self, code, body, kind="application/json"):
        data = body if isinstance(body, bytes) else (
            body.encode("utf-8") if isinstance(body, str) else json.dumps(body).encode("utf-8"))
        self.send_response(code)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def same_origin(self) -> bool:
        host = self.headers.get("Host", "")
        return host.split(":")[0] in {"127.0.0.1", "localhost"} and self.headers.get("X-Mindvault") == "1"

    def do_GET(self):
        url = urlparse(self.path)
        if url.path == "/":
            focus = parse_qs(url.query).get("focus", [self.focus])[0]
            try:
                page, _ = mindmap.render(focus)
            except ValueError:
                page, _ = mindmap.render("root")
            return self.send(200, page, "text/html")
        if not self.same_origin():
            return self.send(403, {"error": "forbidden"})
        if url.path == "/api/ping":
            branch = run("git", "rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
            return self.send(200, {"ok": True, "branch": branch})
        if url.path == "/api/graph":
            return self.send(200, mindmap.render("root")[1])
        if url.path.startswith("/api/job/"):
            job = JOBS.get(url.path.rsplit("/", 1)[-1])
            return self.send(200 if job else 404, job or {"error": "unknown job"})
        self.send(404, {"error": "not found"})

    def do_POST(self):
        if not self.same_origin() or urlparse(self.path).path != "/api/save":
            return self.send(403, {"error": "forbidden"})
        try:
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
            note_path(body["path"])
        except (ValueError, KeyError) as e:
            return self.send(400, {"error": str(e)})
        job_id = uuid.uuid4().hex[:12]
        JOBS[job_id] = {"id": job_id, "step": "queued", "done": False}
        threading.Thread(target=save, args=(JOBS[job_id], body["path"], body.get("content", ""),
                                            body.get("base", "")), daemon=True).start()
        self.send(202, JOBS[job_id])


def serve(port: int = 8765, focus: str = "root") -> None:
    Handler.focus = focus
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    url = f"http://127.0.0.1:{port}/"
    print(f"mind map: {url}  (Ctrl+C to stop)")
    threading.Timer(0.5, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nstopped")

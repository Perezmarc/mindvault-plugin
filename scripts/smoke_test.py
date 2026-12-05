#!/usr/bin/env python3
"""Quick end-to-end check of the packaged plugin, without Claude: scaffold a vault
in a temp folder, capture a dump, close it, then lint and build. Exit 1 on failure."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

PLUGIN = Path(__file__).resolve().parent.parent
CLI = [sys.executable, str(PLUGIN / "tools" / "mindvault.py")]


def run(*args, cwd, stdin=None):
    r = subprocess.run([*CLI, *args], cwd=cwd, input=stdin, capture_output=True, text=True)
    print(f"$ mindvault {' '.join(args)}\n{r.stdout}{r.stderr}".rstrip())
    if r.returncode:
        sys.exit(f"smoke test failed at: mindvault {' '.join(args)}")
    return r.stdout.strip()


with tempfile.TemporaryDirectory() as d:
    run("init", "--owner", "Test", "--timezone", "Europe/Madrid", "--language", "Spanish", cwd=d)
    run("lint", cwd=d)
    run("build", cwd=d)
    dump = run("capture", cwd=d, stdin="comprar bombillas\n")
    (Path(d) / "sub").mkdir()
    status = json.loads(run("status", cwd=Path(d) / "sub"))
    assert status["vault"] and status["inbox"] == 1 and status["owner"] == "Test", status
    run("close", dump, "areas/life-roadmap", cwd=d)
    run("lint", cwd=d)
    run("build", cwd=d)
    run("upstream", "sync", cwd=d)
    run("template", "project", cwd=d)
    assert list((Path(d) / "views").glob("*.html")), "no mind map built"
    hook = subprocess.run([sys.executable, str(PLUGIN / "scripts" / "session_start.py")],
                          input="{}", capture_output=True, text=True,
                          env={"CLAUDE_PROJECT_DIR": d, "PATH": "/usr/bin:/bin"})
    ctx = json.loads(hook.stdout)["hookSpecificOutput"]["additionalContext"]
    assert "mindvault vault (owner: Test)" in ctx, ctx
print("smoke test ok")

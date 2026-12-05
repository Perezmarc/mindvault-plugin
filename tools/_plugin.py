"""Plugin overlay for the framework tools (owned by mindvault-plugin, never synced).

In the framework, each vault carries its own tools/, so the vault root is the
folder above tools/. In the plugin, the tools live in the plugin and act on the
vault you are in: the nearest folder at or above the current directory that
holds VAULT.md, or $MINDVAULT_ROOT when set.

scripts/sync_framework.py patches the framework's tools/vault.py to take ROOT
from here.
"""
import os
import re
from pathlib import Path

MARKERS = ("VAULT.md", ".mindvault.json")  # .mindvault.json: plugin 0.1.x vaults
PLUGIN = Path(__file__).resolve().parent.parent


def find_root(start=None) -> Path:
    env = os.environ.get("MINDVAULT_ROOT")
    if env:
        return Path(env).expanduser().resolve()
    here = Path(start or Path.cwd()).resolve()
    for d in (here, *here.parents):
        if any((d / m).is_file() for m in MARKERS):
            return d
    return here


ROOT = find_root()


def is_vault(root: Path = None) -> bool:
    root = root or ROOT
    return any((root / m).is_file() for m in MARKERS)


VAULT_FIELDS = {
    "owner": r"^- Owner:\s*(.*)$",
    "language": r"^- Owner's language:\s*(.*)$",
    "timezone": r"^- Time zone:\s*(.*)$",
}


def load_config(root: Path = None) -> dict:
    """Owner settings from VAULT.md (the framework's format)."""
    root = root or ROOT
    cfg = {}
    try:
        text = (root / "VAULT.md").read_text(encoding="utf-8")
    except OSError:
        text = ""
    for key, pattern in VAULT_FIELDS.items():
        m = re.search(pattern, text, re.M)
        if m and m.group(1).strip() and m.group(1).strip() != "(name)":
            cfg[key] = m.group(1).strip()
    if not text:  # plugin 0.1.x vault
        try:
            import json
            cfg.update(json.loads((root / ".mindvault.json").read_text(encoding="utf-8")))
        except (OSError, ValueError):
            pass
    return cfg


def plugin_version() -> str:
    import json
    try:
        return json.loads((PLUGIN / ".claude-plugin" / "plugin.json").read_text())["version"]
    except (OSError, ValueError, KeyError):
        return "0"


LOCK = Path(".mindvault") / "plugin.lock"


def vault_plugin_version(root: Path = None) -> str:
    root = root or ROOT
    try:
        return (root / LOCK).read_text(encoding="utf-8").strip()
    except OSError:
        return load_config(root).get("plugin_version", "")


def record_plugin_version(root: Path = None) -> None:
    root = root or ROOT
    (root / LOCK).parent.mkdir(exist_ok=True)
    (root / LOCK).write_text(plugin_version() + "\n", encoding="utf-8")

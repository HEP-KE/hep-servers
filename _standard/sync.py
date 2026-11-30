"""Copy the generic HEP-KE MCP server files into one or more servers.

    python _standard/sync.py sn-mcp-server lattice-mcp-server
    python _standard/sync.py --all            # every server listed in catalog.json with maintained=true
    python _standard/sync.py --check --all    # report drift, change nothing (exit 1 on drift)

Generic files are overwritten verbatim. mcp_server/dispatch.py is copied only
when the server declares hpc = true (desc-mcp-server keeps its superset and is
skipped for that file). .mcp.json is written once from the template if absent;
.gitignore gets any missing template lines appended (server extras are kept).
"""

from __future__ import annotations

import argparse
import filecmp
import json
import shutil
import sys
import tomllib
from pathlib import Path

LIB = Path(__file__).resolve().parents[1]
TEMPLATE = Path(__file__).resolve().parent / "template"

GENERIC = [
    "mcp_server/server.py",
    "mcp_server/cli.py",
    "mcp_server/__init__.py",
    "mcp_server/__main__.py",
    "mcp_server/README.md",
    "tools/meta/__init__.py",
    "tools/meta/skills.py",
    "tests/test_contract.py",
    "tests/smoke_server.py",
    ".github/workflows/ci.yml",
    "run_server.sh",
    ".python-version",
]
HPC_ONLY = ["mcp_server/dispatch.py"]
DISPATCH_SUPERSET = {"desc-mcp-server", "desc-mcp-containers"}


def server_cfg(server: Path) -> dict:
    return tomllib.loads((server / "pyproject.toml").read_text(encoding="utf-8"))["tool"]["mcp-server"]


def files_for(server: Path) -> list[str]:
    files = list(GENERIC)
    if server_cfg(server).get("hpc") and server.name not in DISPATCH_SUPERSET:
        files += HPC_ONLY
    return files


def sync(server: Path, check: bool) -> list[str]:
    drift = []
    for rel in files_for(server):
        src, dst = TEMPLATE / rel, server / rel
        if dst.exists() and filecmp.cmp(src, dst, shallow=False):
            continue
        drift.append(rel)
        if not check:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
    # .gitignore: the template's lines must be present; server-specific extra lines are kept
    gi_dst = server / ".gitignore"
    have = gi_dst.read_text().splitlines() if gi_dst.exists() else []
    missing = [ln for ln in (TEMPLATE / ".gitignore").read_text().splitlines() if ln and ln not in have]
    if missing:
        drift.append(".gitignore")
        if not check:
            gi_dst.write_text("\n".join(have + missing).strip("\n") + "\n")
    mcp_json = server / ".mcp.json"
    if not mcp_json.exists():
        drift.append(".mcp.json")
        if not check:
            prefix = server_cfg(server)["skill_prefix"]
            mcp_json.write_text((TEMPLATE / ".mcp.json").read_text().replace("__PREFIX__", prefix))
    return drift


def maintained() -> list[Path]:
    catalog = json.loads((LIB / "catalog.json").read_text())
    return [LIB / s["dir"] for s in catalog["servers"] if s.get("maintained") and s.get("dir") and s.get("kind") != "library"]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("servers", nargs="*")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    targets = maintained() if a.all else [LIB / s.rstrip("/") for s in a.servers]
    bad = 0
    for server in targets:
        try:
            drift = sync(server, a.check)
        except (FileNotFoundError, KeyError) as exc:
            print(f"{server.name:30s} SKIP ({exc})")
            bad += 1
            continue
        verb = "drift" if a.check else "updated"
        print(f"{server.name:30s} {'ok' if not drift else verb + ': ' + ', '.join(drift)}")
        bad += bool(drift and a.check)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

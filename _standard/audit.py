"""Audit every maintained server against _standard/STANDARD.md.

    python _standard/audit.py                   # print the compliance table
    python _standard/audit.py --write           # also write _standard/AUDIT.md
    python _standard/audit.py --write-catalog   # refresh catalog.json from each pyproject
    python _standard/audit.py --run-tests       # also run each server's offline tests + smoke test in its .venv

Static checks only read files; --run-tests executes `uv run pytest` and the
smoke test inside each server's own environment.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tomllib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sync import LIB, sync  # noqa: E402

README_SECTIONS = ["At a glance", "Tools", "Skills", "Install and run", "Connect a client",
                   "Development and tests", "Limitations"]


def frontmatter_name(path: Path) -> str | None:
    lines = path.read_text(encoding="utf-8").splitlines()
    if lines and lines[0].strip() == "---":
        for line in lines[1:]:
            if line.strip() == "---":
                break
            k, _, v = line.partition(":")
            if k.strip() == "name":
                return v.strip()
    return None


def audit(server: Path, run_tests: bool) -> dict:
    row = {"server": server.name}
    try:
        cfg = tomllib.loads((server / "pyproject.toml").read_text())["tool"]["mcp-server"]
    except (FileNotFoundError, KeyError):
        row["config"] = "MISSING"
        return row
    missing = [k for k in ("name", "skill_prefix", "port", "hpc", "tags", "instructions_file", "tool_modules")
               if k not in cfg]
    row["config"] = "ok" if not missing else "missing " + ",".join(missing)
    row["prefix"], row["port"], row["hpc"], row["tags"] = (cfg.get("skill_prefix"), cfg.get("port"),
                                                           cfg.get("hpc"), cfg.get("tags"))
    try:
        drift = sync(server, check=True)
    except Exception as exc:  # noqa: BLE001
        drift = [f"error {exc}"]
    row["generic"] = "ok" if not drift else f"{len(drift)} drift"
    skills = sorted((server / "skills").glob("*.md"))
    names = {frontmatter_name(p) for p in skills}
    prefix = (cfg.get("skill_prefix") or "").replace("_", "-")
    problems = []
    if len(skills) < 2:
        problems.append("<2")
    if f"{prefix}-tour" not in names:
        problems.append("no tour")
    if cfg.get("hpc") and "hpc-dispatch-handoff" not in names:
        problems.append("no hpc skill")
    row["skills"] = f"{len(skills)}" + ("" if not problems else " (" + ", ".join(problems) + ")")
    row["uv.lock"] = "ok" if (server / "uv.lock").exists() else "missing"
    row[".venv"] = "ok" if (server / ".venv" / "bin" / "python").exists() else "missing"
    row["license"] = "ok" if (server / "LICENSE").exists() else "missing"
    readme = (server / "README.md").read_text(encoding="utf-8") if (server / "README.md").exists() else ""
    heads = set(re.findall(r"^## (.+?)\s*$", readme, flags=re.M))
    miss = [s for s in README_SECTIONS if s not in heads]
    if cfg.get("hpc") and "Run on HPC" not in heads:
        miss.append("Run on HPC")
    row["readme"] = "ok" if not miss else "missing: " + ", ".join(miss)
    if run_tests:
        t = subprocess.run(["uv", "run", "--extra", "dev", "pytest", "-q", "-m", "not network and not slow"],
                           cwd=server, capture_output=True, text=True)
        tail = (t.stdout.strip().splitlines() or ["?"])[-1]
        row["tests"] = tail.strip("= ")
        s = subprocess.run(["uv", "run", "python", "tests/smoke_server.py"], cwd=server,
                           capture_output=True, text=True, timeout=600)
        first = next((ln for ln in s.stdout.splitlines() if "tools:" in ln), "")
        row["smoke"] = first.split(":")[0] if s.returncode == 0 else f"FAIL ({s.returncode})"
    return row


TOOL_LIST = ("import json, anyio; from mcp_server.server import create_server; "
             "print('TOOLS=' + json.dumps([t.name for t in anyio.run(create_server().list_tools)]))")


def list_tools(server: Path) -> list[str] | None:
    """Exported tool names, read from the live server object in the server's own environment."""
    py = next((p for p in (server / ".venv/bin/python", server / ".mcp-env/bin/python") if p.exists()), None)
    if py is None:
        return None
    r = subprocess.run([str(py), "-c", TOOL_LIST], cwd=server, capture_output=True, text=True, timeout=600)
    line = next((ln for ln in r.stdout.splitlines() if ln.startswith("TOOLS=")), None)
    return json.loads(line[6:]) if line else None


def table(rows: list[dict]) -> str:
    cols = list(dict.fromkeys(k for r in rows for k in r))
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for r in rows:
        out.append("| " + " | ".join(str(r.get(c, "")) for c in cols) + " |")
    return "\n".join(out)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--write-catalog", action="store_true")
    ap.add_argument("--run-tests", action="store_true")
    a = ap.parse_args()
    catalog_path = LIB / "catalog.json"
    catalog = json.loads(catalog_path.read_text())
    rows = []
    for s in catalog["servers"]:
        if not s.get("maintained") or not s.get("dir") or s.get("kind") == "library":
            continue
        server = LIB / s["dir"]
        row = audit(server, a.run_tests)
        rows.append(row)
        if a.write_catalog and row.get("config") != "MISSING":
            proj = tomllib.loads((server / "pyproject.toml").read_text())
            cfg = proj["tool"]["mcp-server"]
            s.update(tags=cfg.get("tags", []), hpc=bool(cfg.get("hpc")), port=cfg.get("port"),
                     prefix=cfg.get("skill_prefix"), name=cfg.get("name"),
                     description=proj["project"].get("description") or s.get("description", ""),
                     skills=sorted(p.stem for p in (server / "skills").glob("*.md")))
            tools = list_tools(server)
            if tools is not None:
                s["tools"] = tools
            else:
                print(f"warning: could not list tools for {server.name}", file=sys.stderr)
    md = table(rows)
    print(md)
    if a.write:
        (Path(__file__).parent / "AUDIT.md").write_text("# Compliance with STANDARD.md\n\n" + md + "\n")
    if a.write_catalog:
        catalog_path.write_text(json.dumps(catalog, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())

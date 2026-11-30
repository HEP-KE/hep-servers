"""Build the library website (docs/index.html + docs/servers.json) from catalog.json.

    uv run --no-project --python 3.12 _standard/audit.py --write-catalog   # refresh catalog from the servers
    uv run --no-project --python 3.12 _standard/build_site.py              # render docs/

docs/ is a static GitHub Pages site (no build step on the server, no runtime fetch).
"""

from __future__ import annotations

import datetime as dt
import json
import re
from pathlib import Path

LIB = Path(__file__).resolve().parents[1]
TEMPLATE = Path(__file__).resolve().parent / "site_template.html"
OUT = LIB / "docs"

PUBLIC_FIELDS = ("id", "title", "description", "dir", "repo", "tags", "hpc", "hosted_url", "port", "prefix",
                 "skills", "tools", "maintainer", "kind")
ORDER = {"data": 0, "analysis": 1, "trial": 2, "tutorial": 3}


def sort_key(s: dict):
    cats = [ORDER[t] for t in s.get("tags", []) if t in ORDER]
    return (min(cats) if cats else 9, not s.get("maintained", False), s["title"].lower())


def main() -> int:
    catalog = json.loads((LIB / "catalog.json").read_text())
    servers = sorted(catalog["servers"], key=sort_key)
    public = [{k: s.get(k) for k in PUBLIC_FIELDS if s.get(k) not in (None, [], "")} for s in servers]
    for s in public:  # cards already say "server": drop the boilerplate opening
        d = re.sub(r"^(Production |Minimal )?MCP server (for|exposing|bridging) ", "", s.get("description", ""))
        if d:
            s["description"] = d[0].upper() + d[1:]
    mcp_servers = [s for s in public if s.get("kind") != "library"]
    counts = {
        "__N_SERVERS__": len(mcp_servers),
        "__N_TOOLS__": sum(len(s.get("tools", [])) for s in mcp_servers),
        "__N_SKILLS__": sum(len(s.get("skills", [])) for s in mcp_servers),
        "__N_HPC__": sum(1 for s in mcp_servers if s.get("hpc")),
        "__N_HOSTED__": sum(1 for s in mcp_servers if s.get("hosted_url")),
        "__BUILD_DATE__": dt.date.today().isoformat(),
    }
    html = TEMPLATE.read_text(encoding="utf-8")
    for key, val in counts.items():
        html = html.replace(key, str(val))
    data = json.dumps(public, ensure_ascii=False).replace("</", "<\\/")
    html = html.replace("/*__DATA__*/[]", data)
    OUT.mkdir(exist_ok=True)
    (OUT / "index.html").write_text(html, encoding="utf-8")
    (OUT / "servers.json").write_text(json.dumps(public, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (OUT / ".nojekyll").write_text("")
    print(f"docs/index.html: {len(mcp_servers)} servers, {counts['__N_TOOLS__']} tools, "
          f"{counts['__N_SKILLS__']} skills, {counts['__N_HPC__']} HPC, {counts['__N_HOSTED__']} hosted")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

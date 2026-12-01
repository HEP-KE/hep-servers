"""Scaffold a new server that passes the HEP-KE MCP server standard on day one.

    uv run --no-project --python 3.12 _standard/new_server.py neutrino-mass-server \
        --prefix numass --title "Neutrino mass" --tags analysis particle-physics --hpc \
        --description "Neutrino mass constraints from cosmology and beta decay."

Creates <library>/<name>/ (or --dest DIR/<name>) with the generic files from
_standard/template, a [tool.mcp-server] pyproject, one tool family with a
working example tool + tests, the required skills (tour, recipe, and the HPC
handoff when --hpc), README in the standard sections, MIT LICENSE, and a
catalog.json entry (library destination only). Servers tagged "data" also get
tools/registry.py and catalog / summary-statistic example tools so the data
section of the contract applies.

Naming: data servers <topic>-data-server, everything else <topic>-server.
Then: cd <name> && uv lock && uv sync --extra dev && uv run pytest -m "not network and not slow".
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sync import LIB, TEMPLATE, sync  # noqa: E402

CATEGORIES = {"data", "analysis", "trial", "tutorial"}
DOMAINS = {"cosmology", "particle-physics", "nuclear-physics"}


def next_port() -> int:
    used = {s.get("port") for s in json.loads((LIB / "catalog.json").read_text())["servers"]}
    port = 8015
    while port in used:
        port += 1
    return port


def pyproject(a) -> str:
    modules = ["tools.meta", f"tools.{a.family}"] + (["mcp_server.dispatch"] if a.hpc else [])
    return f'''[build-system]
requires = ["setuptools>=69", "wheel"]
build-backend = "setuptools.build_meta"

[project]
name = "{a.name}"
version = "0.1.0"
description = "{a.description}"
readme = "README.md"
requires-python = ">=3.11"
dependencies = [
    "mcp[cli]>=1.27,<2",
    "pydantic>=2,<3",
    "numpy",
]

[project.optional-dependencies]
dev = ["pytest", "anyio", "ruff"]

[tool.mcp-server]
name = "{a.title} MCP Server"
skill_prefix = "{a.prefix}"
port = {a.port}
hpc = {str(a.hpc).lower()}
tags = {json.dumps(a.tags)}
instructions_file = "mcp_server/INSTRUCTIONS.md"
tool_modules = {json.dumps(modules)}

[tool.setuptools.packages.find]
where = ["."]
include = ["mcp_server*", "tools*"]

[tool.pytest.ini_options]
pythonpath = ["."]
testpaths = ["tests"]
markers = [
    "network: needs internet (deselect with -m 'not network')",
    "slow: takes more than ~30 s (deselect with -m 'not slow')",
]

[tool.ruff]
line-length = 120

[tool.ruff.lint]
select = ["E", "F", "W", "B"]
ignore = ["E501", "B008"]
'''


def kernels_py(a) -> str:
    return f'''"""Pure compute for the {a.family} family.

Kernel functions take JSON-safe arguments and return a JSON-safe dict. They
import only numpy/scipy (and declared pip_deps) so they can also run on a
compute node through HPC dispatch. Replace example_grid with your science.
"""

from __future__ import annotations

import numpy as np


def example_grid(n: int = 50, amplitude: float = 1.0) -> dict:
    """y = amplitude * sin(x) on n points in [0, 2 pi]."""
    x = np.linspace(0.0, 2.0 * np.pi, int(n))
    y = float(amplitude) * np.sin(x)
    return {{"x": x.tolist(), "y": y.tolist(), "y_max": float(y.max()), "n": int(n)}}
'''


def family_init(a) -> str:
    data = "data" in a.tags
    imp_kind = ", data_kind" if data else ""
    np_import = "\nimport numpy as np" if data else ""
    dispatch_manifest = f'''

# HPC dispatch manifest: collected by mcp_server.dispatch.export_dispatch_pack
DISPATCH_KERNELS = {{
    "example_grid": {{
        "function": "{a.family}.kernels.example_grid",
        "args_shape": '{{"n": int, "amplitude": float}}',
        "pip_deps": ["numpy"],
        "duration_hint_s": 600,
        "returns": "x, y lists and y_max",
    }},
}}
''' if a.hpc else ""
    compute_body = (f'''    from mcp_server.dispatch import remote_site, run_kernel

    site = remote_site()
    if site:  # HPC: same kernel on a facility compute node (IRI + Globus)
        res = run_kernel("{a.family}.kernels.example_grid", {{"n": n, "amplitude": amplitude}},
                         pip_deps=["numpy"], duration=600)
        payload = res["result"]
    else:
        payload = kernels.example_grid(n=n, amplitude=amplitude)''' if a.hpc else
                    '''    payload = kernels.example_grid(n=n, amplitude=amplitude)''')
    compute_deco = '@data_kind("summary_statistic")\n' if data else ""
    catalog_tool = f'''

@data_kind("catalog")
@validate_call
def fetch_{a.prefix}_example_catalog(
    n_rows: Annotated[int, Field(ge=1, le=100_000, description="Number of rows in the example catalog.")] = 100,
    output_dir: Annotated[str, Field(description="Directory for the output CSV.")] = "output",
) -> ArtifactResult:
    """Write an example object-level catalog (id, ra, dec, z) to CSV.

    Use it to see how catalog tools look; replace with a real fetch_* tool
    that reads a dataset from tools/registry.py.
    """
    outdir = resolve_outdir(output_dir)
    rng = np.random.default_rng(0)
    path = outdir / "{a.prefix}_example_catalog.csv"
    with path.open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["id", "ra_deg", "dec_deg", "z"])
        for i in range(n_rows):
            w.writerow([i, rng.uniform(0, 360), np.degrees(np.arcsin(rng.uniform(-1, 1))), rng.uniform(0.01, 2.0)])
    return ok(f"Wrote {{n_rows}} rows to {{path.name}}.", [path], n_rows=n_rows, columns=["id", "ra_deg", "dec_deg", "z"])
''' if data else ""
    weight_line = (f'compute_{a.prefix}_example.weight = "heavy"  # serialized + heartbeated; dispatchable on HPC\n'
                   if a.hpc else "")
    tools = [f"compute_{a.prefix}_example"] + ([f"fetch_{a.prefix}_example_catalog"] if data else [])
    return f'''"""{a.title} tools (family: {a.family}).

Every name in __all__ is registered as an MCP tool by the generic wrapper.
Tools: @validate_call, Field descriptions, a docstring that says WHEN to use
the tool, files written to output_dir, results returned via ok(...).
"""

from __future__ import annotations

import csv
from typing import Annotated
{np_import}
from pydantic import Field, validate_call

from ..common import ArtifactResult{imp_kind}, ok, resolve_outdir
from . import kernels

__all__ = {json.dumps(tools)}
{dispatch_manifest}

{compute_deco}@validate_call
def compute_{a.prefix}_example(
    n: Annotated[int, Field(ge=2, le=100_000, description="Number of grid points.")] = 50,
    amplitude: Annotated[float, Field(gt=0, description="Amplitude of the example curve.")] = 1.0,
    output_dir: Annotated[str, Field(description="Directory for the output CSV.")] = "output",
) -> ArtifactResult:
    """Example compute tool: evaluate a curve on a grid and write it to CSV.

    Use it to check the server end to end (and, on HPC servers, dispatch);
    replace it with the server's real science tools.
    """
{compute_body}
    outdir = resolve_outdir(output_dir)
    path = outdir / f"{a.prefix}_example_n{{n}}.csv"
    with path.open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["x", "y"])
        w.writerows(zip(payload["x"], payload["y"], strict=True))
    return ok(f"Wrote {{payload['n']}} points to {{path.name}}; max y = {{payload['y_max']:.4g}}.", [path],
              n=payload["n"], y_max=payload["y_max"])

{weight_line}{catalog_tool}'''


def registry_py(a) -> str:
    return f'''"""Datasets this server exposes: the single source of truth for data.

products are grouped by data kind: catalog (object-level), summary_statistic
(measurements with covariance), published_result (comparison only).
"""

DATASETS = {{
    "example": {{
        "title": "Example dataset (replace)",
        "products": {{
            "catalog": ["example object catalog (id, ra, dec, z)"],
            "summary_statistic": ["example curve on a grid"],
            "published_result": [],
        }},
        "access": "generated locally",
        "urls": [],
        "citation": "n/a",
        "tools": ["fetch_{a.prefix}_example_catalog", "compute_{a.prefix}_example"],
    }},
}}
'''


def skill(name: str, description: str, body: str) -> str:
    return f"---\nname: {name}\ndescription: {description}\n---\n\n{body.strip()}\n"


def skills(a) -> dict[str, str]:
    p, t = a.prefix, a.title
    step3 = f"3. `fetch_{p}_example_catalog` - writes an example object catalog.\n" if "data" in a.tags else ""
    tour = f"""# {t} tour

1. `list_{p}_skills` - see the recipes this server ships.
2. `compute_{p}_example` with `n=50`, `output_dir="<run dir>"` - writes a CSV and reports y_max (1.0 for amplitude 1).
{step3}
Report the files written and the summary numbers. Replace this tour once the server has real tools.
"""
    recipe = f"""# Example recipe

Chain tools into an analysis:
1. `compute_{p}_example` with `amplitude=2` and `n=200`.
2. Check: `y_max` must be close to 2. If not, stop and report.
3. Report the CSV path and y_max. Replace this recipe with a real science workflow.
"""
    out = {f"{p.replace('_', '-')}-tour": (f"Guided first run through the {t} server's main tools", tour),
           f"{p.replace('_', '-')}-example-recipe": ("Example multi-step recipe built from this server's tools", recipe)}
    if a.hpc:
        out["hpc-dispatch-handoff"] = (
            f"Run the {t} server's heavy kernel on ALCF Polaris or NERSC Perlmutter through the hep-genesis IRI engine",
            f"""# HPC dispatch handoff

This server holds no facility credentials. Facility access goes through IRI
(job submission) and Globus / the IRI filesystem API (staging) via the
hep-genesis engine. Tool names `set_dispatch`, `get_dispatch`, `auth_status`,
`export_dispatch_pack` are matched by the hep-genesis harness.

## Kernels
| kernel | when worth dispatching | duration_hint_s |
|---|---|---|
| `{a.family}.kernels.example_grid` | very large `n` (example only) | 600 |

## Client-side (hosted servers)
1. `export_dispatch_pack` -> save `files`, read `kernels`.
2. On the client's facility server: `run_pack_kernel(pack=<saved>/tools, function="{a.family}.kernels.example_grid", args={{"n": 100000}}, pip_deps=["numpy"])`.

## Server-side (own machine)
1. `auth_status` -> tokens must be available.
2. `set_dispatch("polaris" | "perlmutter")`; `compute_{p}_example` then runs on the facility. `set_dispatch("local")` to undo.
3. Never blind-retry a failed dispatch: surface the error.
""")
    return {k: skill(k, d, b) for k, (d, b) in out.items()}


def tests_py(a) -> str:
    data = "data" in a.tags
    return f'''"""Science tests for the {a.family} family (example - replace with real checks)."""

import csv

from tools.{a.family} import compute_{a.prefix}_example{f", fetch_{a.prefix}_example_catalog" if data else ""}
from tools.{a.family}.kernels import example_grid


def test_kernel_values():
    out = example_grid(n=101, amplitude=2.0)
    assert out["n"] == 101 and abs(out["y_max"] - 2.0) < 1e-3


def test_compute_tool_writes_csv(tmp_path):
    r = compute_{a.prefix}_example(n=50, output_dir=str(tmp_path))
    assert r.status == "success" and len(r.files) == 1
    with open(r.files[0]) as fh:
        rows = list(csv.reader(fh))
    assert rows[0] == ["x", "y"] and len(rows) == 51
{f"""

def test_catalog_tool(tmp_path):
    r = fetch_{a.prefix}_example_catalog(n_rows=10, output_dir=str(tmp_path))
    assert r.metadata["n_rows"] == 10 and r.metadata["data_kind"] == "catalog"
""" if data else ""}'''


def readme(a) -> str:
    owner_repo = f"{a.owner}/{a.name}"
    tags = " ".join(f"`{t}`" for t in a.tags) + (" `HPC`" if a.hpc else "")
    cat = ", ".join(t for t in a.tags if t in CATEGORIES)
    dom = ", ".join(t.replace("-", " ") for t in a.tags if t in DOMAINS) or "-"
    tools = [f"`list_{a.prefix}_skills` / `load_{a.prefix}_skill` | server-side skills (also MCP prompts)"]
    if "data" in a.tags:
        tools.insert(0, f"`list_{a.prefix}_datasets` / `describe_{a.prefix}_dataset` | datasets this server exposes")
        tools.append(f"`fetch_{a.prefix}_example_catalog` | example catalog (replace)")
    tools.append(f"`compute_{a.prefix}_example` | example compute tool (replace)")
    if a.hpc:
        tools.append("`set_dispatch` / `get_dispatch` / `auth_status` / `export_dispatch_pack` | HPC dispatch")
    hpc = f"""
## Run on HPC

Heavy kernels (`DISPATCH_KERNELS` in `tools/{a.family}/__init__.py`) run on ALCF Polaris or NERSC
Perlmutter through the hep-genesis IRI engine. Hosted: `export_dispatch_pack` hands the kernels to the
client. Own machine: `auth_status`, then `set_dispatch("polaris" | "perlmutter")`. See the
`hpc-dispatch-handoff` skill.
""" if a.hpc else ""
    sk = "\n".join(f"| `{k}` | {v.splitlines()[2].removeprefix('description: ')} |" for k, v in skills(a).items())
    return f"""# {a.name}

[![CI](https://github.com/{owner_repo}/actions/workflows/ci.yml/badge.svg)](https://github.com/{owner_repo}/actions/workflows/ci.yml)
{tags}  ·  part of the [HEP-KE MCP server library](https://hep-ke.github.io/hep-servers/)

{a.description}

## At a glance

| | |
|---|---|
| Category | {cat} |
| Domain | {dom} |
| HPC dispatch | {"yes (IRI + Globus via hep-genesis)" if a.hpc else "no"} |
| Skill prefix | `{a.prefix}` (`list_{a.prefix}_skills`, `load_{a.prefix}_skill`) |
| Default port | `{a.port}` (streamable-http) |
| Hosted endpoint | none |

## The science

TODO: what this server gives an agent, for which question, built on which code or data.

## Tools

| tool | what it does |
|---|---|
""" + "\n".join(f"| {t} |" for t in tools) + f"""

## Skills

| skill | use it to |
|---|---|
{sk}

## Install and run

```bash
git clone https://github.com/{owner_repo}.git && cd {a.name}
uv sync                                   # this server's own .venv from uv.lock
./run_server.sh                           # stdio (what agent clients launch)
./run_server.sh --transport streamable-http --port {a.port}   # http://127.0.0.1:{a.port}/mcp
```

## Connect a client

```bash
claude mcp add {a.prefix} -- /path/to/{a.name}/run_server.sh
```

Claude Desktop, Codex, ChatGPT, Antigravity and hep-genesis-agent: see
[the library site](https://hep-ke.github.io/hep-servers/#connect).
{hpc}
## Development and tests

```bash
uv sync --extra dev
uv run ruff check .
uv run pytest -m "not network and not slow"
uv run python tests/smoke_server.py
```

The generic files (`mcp_server/`, `tools/meta/`, `tests/test_contract.py`, `tests/smoke_server.py`, CI)
come from the HEP-KE MCP server standard; do not edit them per server.

## Limitations

TODO.

## Citation and license

MIT - see LICENSE.
"""


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("name", help="repo/folder name: <topic>-data-server or <topic>-server")
    ap.add_argument("--prefix", required=True, help="skill prefix (python identifier), e.g. numass")
    ap.add_argument("--title", required=True, help="short human title, e.g. 'Neutrino mass'")
    ap.add_argument("--description", required=True, help="one sentence for README, catalog and website")
    ap.add_argument("--tags", nargs="+", required=True, help=f"from {sorted(CATEGORIES | DOMAINS)}")
    ap.add_argument("--hpc", action="store_true", help="ship IRI dispatch (dispatch.py, kernels, handoff skill)")
    ap.add_argument("--port", type=int, help="default: next free port after the catalog's")
    ap.add_argument("--family", help="tools sub-package name (default: the prefix)")
    ap.add_argument("--owner", default="HEP-KE", help="GitHub owner for links (HEP-KE or nesar)")
    ap.add_argument("--dest", type=Path, default=LIB, help="parent folder (default: the library)")
    a = ap.parse_args()

    if not a.prefix.isidentifier():
        ap.error("--prefix must be a python identifier")
    bad = set(a.tags) - CATEGORIES - DOMAINS
    if bad or not set(a.tags) & CATEGORIES:
        ap.error(f"tags need one category from {sorted(CATEGORIES)}; unknown: {sorted(bad)}")
    expected = "-data-server" if "data" in a.tags else "-server"
    if not a.name.endswith(expected):
        print(f"note: naming convention is <topic>{expected}", file=sys.stderr)
    a.family = a.family or a.prefix
    a.port = a.port or next_port()
    root = a.dest / a.name
    if root.exists():
        ap.error(f"{root} already exists")

    (root / "tools" / a.family).mkdir(parents=True)
    (root / "skills").mkdir()
    (root / "tests").mkdir()
    (root / "pyproject.toml").write_text(pyproject(a))
    sync(root, check=False)  # generic files (+ dispatch.py when hpc), .mcp.json, .gitignore
    shutil.copy2(TEMPLATE / "tools" / "common.py", root / "tools" / "common.py")
    (root / "tools" / "__init__.py").write_text("")
    (root / "tools" / a.family / "__init__.py").write_text(family_init(a))
    (root / "tools" / a.family / "kernels.py").write_text(kernels_py(a))
    if "data" in a.tags:
        (root / "tools" / "registry.py").write_text(registry_py(a))
    (root / "mcp_server" / "INSTRUCTIONS.md").write_text(
        f"{a.title} server. {a.description} Start with list_{a.prefix}_skills and load the "
        f"{a.prefix.replace('_', '-')}-tour skill. Tools write files to output_dir and return their paths; "
        "pass file paths between tools, never raw arrays.\n")
    for name, text in skills(a).items():
        (root / "skills" / f"{name}.md").write_text(text)
    (root / "tests" / f"test_{a.family}.py").write_text(tests_py(a))
    (root / "README.md").write_text(readme(a))
    (root / "LICENSE").write_text(
        (LIB / "science-starter-server" / "LICENSE").read_text()
        if (LIB / "science-starter-server" / "LICENSE").exists()
        else f"MIT License\n\nCopyright (c) {dt.date.today().year} Nesar Ramachandra\n")

    if a.dest.resolve() == LIB:
        cat_path = LIB / "catalog.json"
        cat = json.loads(cat_path.read_text())
        cat["servers"].append({"id": a.name.removesuffix("-server").removesuffix("-data"), "dir": a.name,
                               "title": a.title, "repo": f"{a.owner}/{a.name}", "maintained": True,
                               "maintainer": "nesar", "hosted_url": None, "description": a.description})
        cat_path.write_text(json.dumps(cat, indent=2) + "\n")
        (LIB / ".gitignore").write_text((LIB / ".gitignore").read_text() + f"/{a.name}/\n")

    print(f"Created {root}  (prefix {a.prefix}, port {a.port}, hpc {a.hpc}, tags {a.tags})")
    print(f"Next: cd {root} && git init -b main && uv lock && uv sync --extra dev && "
          "uv run ruff check . && uv run pytest -m 'not network and not slow' && uv run python tests/smoke_server.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

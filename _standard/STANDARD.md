# HEP-KE MCP server standard (v1)

Every MCP server maintained in this library has the same layout, the same
generic wrapper, the same test contract and the same CI, so an agent (or a
person) that knows one server knows them all. The data-server family
(sn / galaxy-surveys / cmb-data / weak-lensing / clusters) already followed
this shape; v1 generalises it to analysis, trial and tutorial servers and
makes HPC dispatch optional.

New servers: `python _standard/new_server.py <topic>-server --prefix p --title T --tags ...`
(scaffold that passes this standard; data servers are named `<topic>-data-server`).

Generic files live in `_standard/template/`. Copy them with
`python _standard/sync.py <server-dir>`; check every server with
`python _standard/audit.py`.

## Layout

```
<name>/
  pyproject.toml          [project] + [tool.mcp-server] (below) + dev extra
  uv.lock                 committed; the server's own environment is .venv (uv sync)
  .python-version         3.12
  .mcp.json  run_server.sh  .gitignore  LICENSE  README.md
  .github/workflows/ci.yml                                   GENERIC
  mcp_server/
    server.py cli.py __init__.py __main__.py README.md       GENERIC (never edited per server)
    dispatch.py                                              GENERIC, only when hpc = true
    INSTRUCTIONS.md       the server's instructions string (per server)
  tools/
    common.py             ArtifactResult, ok(), data_kind(), REPO_ROOT, DATA_KINDS (+ server helpers)
    meta/                 GENERIC: list_<p>_skills, load_<p>_skill (+ list/describe datasets)
    registry.py           data servers only: DATASETS, the single source of truth for data
    <family>/             one sub-package (or module) per tool family; __all__ = exposed tools
    <family>/kernels.py   hpc servers: dispatchable compute, JSON in -> JSON out, numpy/scipy only
  skills/*.md             server-side skills, also served as MCP prompts
                          REQUIRED: <prefix>-tour.md + >=1 science recipe
                          REQUIRED when hpc = true: hpc-dispatch-handoff.md
  tests/
    test_contract.py      GENERIC contract (core / hpc / data sections)
    smoke_server.py       GENERIC live stdio smoke test
    test_<family>.py      science tests; downloads marked @pytest.mark.network, slow ones @pytest.mark.slow
  docs/                   optional: figures, notes, SERVER_NOTES.md
```

## `[tool.mcp-server]`

```toml
[tool.mcp-server]
name = "Supernova Cosmology MCP Server"   # FastMCP server name
skill_prefix = "sn"                        # tool names: list_sn_skills, load_sn_skill, ...
port = 8010                                # streamable-http default
hpc = true                                 # ships mcp_server/dispatch.py + kernels
tags = ["data", "cosmology"]               # category + domain, shared vocabulary below
instructions_file = "mcp_server/INSTRUCTIONS.md"
tool_modules = ["tools.meta", "tools.sn", "mcp_server.dispatch"]   # meta first, dispatch last iff hpc
```

Tags: one or more categories `data`, `analysis`, `trial`, `tutorial`, plus
domains `cosmology`, `particle-physics`, `nuclear-physics`. HPC is the `hpc` flag, not a tag. The library
website reads these fields, so this table is the single source of truth.

Ports: 8000 starter, 8001 spectra, 8002 gaia, 8003 cosmic, 8004 desc,
8005 lattice, 8006 bbn, 8007 sterile-nu-bbn, 8008 inelastic-dm,
8010 sn, 8011 galaxy-surveys, 8012 cmb-data, 8013 weak-lensing, 8014 clusters.

## Tools

- Every tool: `@validate_call`, `Annotated[..., Field(description=...)]`
  arguments, a docstring that says WHEN to use it, returns `ArtifactResult`
  via `ok(message, files, **metadata)`.
- Files, not arrays: compute tools write CSV/NPZ/FITS to `output_dir`; plot
  tools take those paths and write PNGs. Keep metadata small.
- Naming: `fetch_*`, `compute_*` / `fit_*`, `plot_*`, `compare_*`.
- Slow tools set `fn.weight = "heavy"`; the wrapper serializes them and
  sends MCP progress heartbeats.
- Data servers tag every tool with `@data_kind(...)` and keep a registry
  (see the data-family conventions in `supernova-data-server/docs/CONVENTIONS.md`).

## HPC dispatch (IRI / Globus) - `hpc = true`

One implementation everywhere: `mcp_server/dispatch.py` from the template
(desc-mcp-server carries a superset with container and env-kernel extras).

- Tool names `set_dispatch`, `get_dispatch`, `auth_status`,
  `export_dispatch_pack` are matched by the hep-genesis harness; never rename.
- Each tool family declares `DISPATCH_KERNELS = {key: {"function":
  "<family>.kernels.<fn>", "args_shape", "pip_deps", "duration_hint_s",
  "returns"}}`.
- Heavy tools branch on `remote_site()`: `run_kernel(...)` when a site is
  set, the same kernel locally otherwise. Results are identical.
- Client-side (hosted) mode: `export_dispatch_pack` hands the kernels to the
  client's hep-genesis harness, which owns tokens, project and workdir.
- Server-side mode: `set_dispatch("polaris" | "perlmutter")` on your own
  machine; facility settings come from the user's hep-genesis sign-in.
- No SSH, no batch scripts, no credentials in the server.
- On the node the engine stubs only the top-level `tools/__init__.py`, so
  importing `<family>.kernels` still runs the family `__init__` and
  `tools/common.py`. `dispatch.py` therefore adds `pydantic` to every
  pip-built kernel environment (`PACK_BASE_DEPS`). Kernel modules themselves
  import only numpy/scipy/astropy and their declared `pip_deps`; never
  matplotlib or mcp at module scope in a family `__init__`.

## Environments

Each server has its own `.venv`, created by `uv sync --extra dev` from the
committed `uv.lock`. `run_server.sh` uses `$MCP_PYTHON` if set, else
`.mcp-env/bin/python` if present, else `.venv/bin/python`. Servers with a
non-pip stack (desc: micromamba `.mcp-env`) document it in `ENVIRONMENT.md`;
their uv `.venv` is the light slice that CI tests. A kernel with no pip
requirements (lock/env kernels) declares `pip_deps: []`.

## CI/CD (`.github/workflows/ci.yml`)

| job | when | what |
|---|---|---|
| test | push, PR | `ruff check`, `pytest -m "not network and not slow"`, live stdio smoke test; Python 3.11 and 3.12 |
| network | weekly, manual | `pytest -m network` (public data downloads) |
| build | push, PR, tags | `uv build`; on a `v*` tag the wheel and sdist are attached to a GitHub release |

## README sections (in order)

1. Title, CI badge, tags line, one-paragraph summary
2. At a glance (category, domain, HPC, skill prefix, port, hosted endpoint)
3. The science / Data
4. Tools (table)
5. Skills (table)
6. Install and run
7. Connect a client (link to the library site for every client)
8. Run on HPC (hpc servers only)
9. Development and tests
10. Limitations
11. Citation and license

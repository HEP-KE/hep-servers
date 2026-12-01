# Bringing an existing server into the library

Used for the 14 original servers (Nov 2026). Work on a `standardize` branch; the maintainer
commits/pushes.

1. **Branch.** `git switch -c standardize` from main, or from a `dispatch` branch that holds HPC
   work (merge it if main moved on). Preserve uncommitted user changes first.
2. **Capture the old tool list** (names + schemas) from the running server before touching it;
   compare after. Never rename science tools (hosted users depend on them). Pick `skill_prefix`
   so existing `list_<p>_skills` / `load_<p>_skill` names survive.
3. **pyproject:** requires-python >=3.11; `mcp[cli]>=1.27,<2`, `pydantic>=2,<3`; `dev` extra
   (pytest, anyio, ruff + anything tests need); `[tool.mcp-server]` name, skill_prefix, port,
   hpc, tags, instructions_file, tool_modules (tools.meta first, mcp_server.dispatch last iff hpc);
   setuptools include `mcp_server*`, `tools*`; pytest markers network + slow; ruff E,F,W,B.
4. **Diff old wrapper vs template** (`server.py`, `cli.py`, `dispatch.py`, `tools/meta`) so no
   feature is lost: inline instructions -> `mcp_server/INSTRUCTIONS.md`; extra discovery tools ->
   their own module (desc: `tools/desc_meta`, cosmic: `tools/emulators`); old full-tool smoke
   scripts -> keep under another name (`smoke_tools.py`, `smoke_deploy.py`).
5. **tools/common.py** must export REPO_ROOT, ArtifactResult, ok, DATA_KINDS, data_kind
   (copy from the template, keep server helpers).
6. **Sync:** `_standard/sync.py <dir>`. Tools registered from `mcp_server/__init__.py` must move
   into `tools/<family>/` with `__all__`.
7. **Skills:** `<p>-tour.md`, >=1 recipe, `hpc-dispatch-handoff.md` when hpc; real tool names.
8. **HPC:** kernels in `tools/<family>/kernels.py`, JSON in -> JSON out; `DISPATCH_KERNELS`
   manifest; heavy tools branch on `remote_site()`; unit-test kernels locally. Lock/env kernels
   declare `pip_deps: []` and `env_setup_required`.
9. **Environment:** `uv lock && uv sync --extra dev`; commit `uv.lock`. Conda-only stacks stay
   in `.mcp-env` / a conda env and are documented in `ENVIRONMENT.md`; the uv `.venv` is the
   light slice CI tests.
10. **Tests + checks:** ruff, `pytest -m "not network and not slow"`, smoke test, `uv lock --check`.
11. **README** in the standard sections (keep all existing content); `.mcp.json` launches
    `./run_server.sh`; MIT LICENSE if missing.
12. **Deploy notes:** new default port per server; deploy files must pass `--port` explicitly.
13. **Audit** row ok in every column, catalog refresh, site rebuild, PR description in `_prs/`.

---
name: hep-server-library
description: Create, migrate, test and publish MCP servers in the HEP-KE server library (hep-servers). Use when adding a new science MCP server, bringing an existing server into the library, renaming one, changing the shared standard, or updating the catalog / website at hep-ke.github.io/hep-servers.
---

# HEP-KE server library

Library root: `~/Projects/Tutorials/HEPKE/MCPs_servers` (hub repo `HEP-KE/hep-servers`,
site https://hep-ke.github.io/hep-servers/ served from `docs/`). Each server is its own git
repo checked out side by side; the hub tracks only `_standard/`, `catalog.json`, `docs/`,
`README.md`, `run_servers.sh` and this skill.

Read `_standard/STANDARD.md` before changing any server. System python is 3.9: run every
library script as `uv run --no-project --python 3.12 _standard/<script>.py`.

## Rules the maintainer set
- **Do not run `git commit` or `git push`** unless asked in that conversation. Prepare changes,
  run the checks, then hand over exact commands. GitHub-side actions that create or rename repos
  need an explicit ask too.
- **Collaborators' servers are listed, never checked out or pushed** (SLD by scorrodi,
  OpenCosmo by michaelbuehlmann, OpenCosmo Portal at ALCF): catalog entry with `dir: null`
  and the hosted URL only.
- **Names:** data servers `<topic>-data-server`, everything else `<topic>-server`
  (no "mcp" in new names; `<topic>` is a 1-2 word description). Exception kept on purpose:
  `desc_mcp_server`.
- **Owners:** cosmology / shared servers in `HEP-KE`; trial physics servers in `nesar`.
- **Tags:** categories `data`, `analysis`, `trial`, `tutorial`; domains `cosmology`,
  `particle-physics`, `nuclear-physics`. HPC is `hpc = true`, never a tag.
- Experimental work stays a branch of its repo (e.g. desc `containers`), not a separate folder.

## New server
1. Scaffold (picks the next free port, adds the catalog entry and hub .gitignore line):
   ```bash
   uv run --no-project --python 3.12 _standard/new_server.py <topic>-server \
     --prefix <p> --title "<Title>" --tags analysis particle-physics [--hpc] [--owner nesar] \
     --description "<one sentence: what an agent gets from it>"
   cd <topic>-server && git init -b main && uv lock && uv sync --extra dev
   ```
   Data servers (`--tags data ...`) also get `tools/registry.py` and catalog / summary-statistic tools.
2. Replace the example tool in `tools/<p>/__init__.py` and `kernels.py` with real science, keeping
   the tool rules: `@validate_call`, `Annotated[..., Field(description=...)]`, a docstring that says
   WHEN to use it, files to `output_dir`, `return ok(message, files, **metadata)`. Slow tools:
   `fn.weight = "heavy"`. HPC: add each heavy kernel to `DISPATCH_KERNELS` and branch on
   `remote_site()` (pattern already in the scaffold). Kernels import only numpy/scipy/declared deps.
3. Rewrite the skills (`skills/<p>-tour.md`, recipes, `hpc-dispatch-handoff.md`) with real tool
   names and numbers from real runs; frontmatter `name` = file stem.
4. Write real science tests (`tests/test_<p>.py`); mark downloads `@pytest.mark.network`, >30 s
   `@pytest.mark.slow`. Fill README TODOs (science, limitations, citation).
5. Check exactly what CI runs:
   ```bash
   uv run ruff check . && uv lock --check \
     && uv run pytest -m "not network and not slow" && uv run python tests/smoke_server.py
   ```
6. Library: `uv run --no-project --python 3.12 _standard/audit.py --run-tests --write-catalog`
   (row must be ok in every column), then `_standard/build_site.py`.
7. Hand over to the maintainer: `gh repo create <owner>/<name> --public --description "..."`,
   first commit + push, PR from a branch if main exists, hub commit + push (site updates in minutes).

## Existing server into the library
See `reference/migrate-existing.md` (checklist used for the 14 original servers).

## Changing the shared standard
Edit `_standard/template/...`, then `_standard/sync.py --all` (desc keeps its own superset
`dispatch.py`), run the audit with tests, and hand over one commit per server repo. Update
`STANDARD.md` in the same change.

## Running servers locally
`./run_servers.sh [tag ...|id ...]` in the hub starts servers as `http://127.0.0.1:<port>/mcp`
(default: all `data` servers), logs in `logs/`, Ctrl+C stops all. Each server alone:
`./run_server.sh` (stdio) or `./run_server.sh --transport streamable-http`.
`run_server.sh` uses `$MCP_PYTHON`, else `.mcp-env/bin/python`, else `.venv/bin/python`
(cosmo-emulator full stack: `MCP_PYTHON=~/anaconda3/envs/cosmic-emu/bin/python`).

## Gotchas seen before
- zsh does not word-split `$var` in loops; pass flags literally or use Python for multi-file work.
- Moving/renaming a server folder breaks `.venv` script shebangs: `uv sync --reinstall --extra dev`.
- Renaming a package (`[project].name`) moves its data cache `~/.cache/cosmo-mcp/<name>`.
- Repos with a `legacy` remote need `gh ... -R owner/repo` or `gh repo set-default`.
- Hosted servers (cosmic / gaia / spectra at `*.77-42-88-84.sslip.io`) must pass `--port` explicitly
  if their deploy relied on the old 8000 default.
- The dispatch engine stubs only `tools/__init__.py` on the node; family `__init__` and
  `tools/common.py` still import pydantic, which `dispatch.py` adds automatically.

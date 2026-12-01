# <repo-name>

[![CI](https://github.com/<owner>/<repo>/actions/workflows/ci.yml/badge.svg)](https://github.com/<owner>/<repo>/actions/workflows/ci.yml)
`<category>` `<domain>` `HPC`  ·  part of the [HEP-KE MCP server library](https://hep-ke.github.io/hep-servers/)

One paragraph: what this server gives an agent, for which science question,
and what it is built on.

## At a glance

| | |
|---|---|
| Category | data / analysis / trial / tutorial |
| Domain | cosmology / particle physics / nuclear physics |
| HPC dispatch | yes (IRI + Globus via hep-genesis) / no |
| Skill prefix | `<p>` (`list_<p>_skills`, `load_<p>_skill`) |
| Default port | `<port>` (streamable-http) |
| Hosted endpoint | `<url>` or none |

## The science

(Data servers: call this section **Data** and list datasets, data kinds,
access - bundled / downloaded on first use - and citations.)

## Tools

| tool | what it does |
|---|---|
| `list_<p>_skills` / `load_<p>_skill` | server-side skills (also served as MCP prompts) |
| ... | ... |

## Skills

| skill | use it to |
|---|---|
| `<p>-tour` | a guided first run through the main tools |
| ... | ... |

## Install and run

```bash
git clone https://github.com/<owner>/<repo>.git && cd <repo>
uv sync                                  # creates this server's own .venv from uv.lock
./run_server.sh                          # stdio (what agent clients launch)
./run_server.sh --transport streamable-http --port <port>   # URL endpoint at http://127.0.0.1:<port>/mcp
```

## Connect a client

Claude Code (from the repo directory, `.mcp.json` is picked up automatically):

```bash
claude mcp add <p> -- /path/to/<repo>/run_server.sh
```

Claude Desktop, Codex, ChatGPT, Antigravity and hep-genesis-agent: see
[the library site](https://hep-ke.github.io/hep-servers/#connect).

## Run on HPC

(hpc servers only) Heavy kernels, client-side pack export vs server-side
`set_dispatch`, and the `hpc-dispatch-handoff` skill.

## Development and tests

```bash
uv sync --extra dev
uv run ruff check .
uv run pytest -m "not network and not slow"   # contract + science tests (what CI runs)
uv run pytest -m network                       # tests that download public data
uv run python tests/smoke_server.py            # live stdio server: lists tools and prompts
```

The generic files (`mcp_server/`, `tools/meta/`, `tests/test_contract.py`,
`tests/smoke_server.py`, CI) come from the HEP-KE MCP server standard; do not
edit them per server.

## Limitations

## Citation and license

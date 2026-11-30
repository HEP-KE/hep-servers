# HEP-KE MCP server library

One place for the MCP servers built across HEP-KE projects: the catalog, the
shared server standard, and the public website
(<https://hep-ke.github.io/hep-mcp-servers/>).

Each server is its own git repository, checked out side by side in this
folder. This hub repository tracks only the shared pieces and ignores the
server checkouts.

```
catalog.json            every server: repo, tags, HPC, hosted endpoint, tools, skills
_standard/
  STANDARD.md           layout, [tool.mcp-server], HPC dispatch, environments, CI, README sections
  template/             generic files shared verbatim by every server
  README.template.md    README skeleton
  sync.py               copy generic files into servers / check drift
  audit.py              compliance table, test runner, catalog refresh
  build_site.py         render docs/ from catalog.json
  site_template.html    website template (hep-genesis-releases theme)
docs/                   the GitHub Pages site (generated)
README.txt              original goals and server list
```

## Servers

| server | repo | tags | HPC |
|---|---|---|---|
| desc-mcp-server | nesar/desc_mcp_server | analysis, cosmology | yes |
| cosmic_emulator_server | HEP-KE/cosmic_emulator_server | analysis, cosmology | yes |
| spectra-mcp-server | HEP-KE/spectra-mcp-server | analysis, cosmology | yes |
| gaia-mcp-server | HEP-KE/gaia-mcp-server | data, cosmology | yes |
| sn-mcp-server | nesar-ai-assistant/sn-mcp-server | data, cosmology | yes |
| galaxy-surveys-mcp-server | nesar-ai-assistant/galaxy-surveys-mcp-server | data, cosmology | yes |
| cmb-data-mcp-server | nesar-ai-assistant/cmb-data-mcp-server | data, cosmology | yes |
| weak-lensing-mcp-server | nesar-ai-assistant/weak-lensing-mcp-server | data, cosmology | yes |
| clusters-mcp-server | nesar-ai-assistant/clusters-mcp-server | data, cosmology | yes |
| lattice-mcp-server | nesar/lattice-mcp-server | analysis, physics | no |
| bbn-mcp-server | nesar/bbn-mcp-server | analysis, trial, cosmology, physics | yes |
| sterile-nu-bbn-server | nesar-ai-assistant/sterile-nu-bbn-server | analysis, trial, physics, cosmology | yes |
| inelastic-dm-server | nesar-ai-assistant/inelastic-dm-server | analysis, trial, physics | yes |
| science-mcp-server-starter | HEP-KE/science-mcp-server-starter | tutorial | no |
| mcp-server-toolkit | nesar-ai-assistant/mcp-server-toolkit | tutorial (library) | no |
| sld-mcp | HEP-KE/sld-mcp (scorrodi) | data, physics | hosted only |
| CosmoExplorer | endpoint only, https://cosmoexplorer.alcf.anl.gov/mcp | data, cosmology | hosted only |

`catalog.json` is the source of truth; `target_repo` records the planned
moves from README.txt.

## Everyday commands

System Python here is 3.9, so run the scripts with uv:

```bash
uv run --no-project --python 3.12 _standard/sync.py --check --all   # generic-file drift
uv run --no-project --python 3.12 _standard/audit.py --run-tests    # compliance + every server's tests
uv run --no-project --python 3.12 _standard/audit.py --write-catalog
uv run --no-project --python 3.12 _standard/build_site.py           # regenerate docs/
```

Set up one server:

```bash
cd sn-mcp-server && uv sync --extra dev && ./run_server.sh
```

## Old locations

The servers used to live in `~/Projects/Tutorials/` and
`~/Projects/Tutorials/HEPKE/`. Those paths are now symlinks to the folders
here, so notebooks and scripts that use the old paths keep working. Remove
the symlinks once nothing refers to them.

# HEP-KE MCP server library

One place for the MCP servers built across HEP-KE projects: the catalog, the
shared server standard, and the public website
(<https://hep-ke.github.io/hep-servers/>).

Each server is its own git repository, checked out side by side in this
folder. This hub repository tracks only the shared pieces and ignores the
server checkouts.

```
catalog.json            every server: repo, tags, HPC, hosted endpoint, tools, skills
_standard/
  STANDARD.md           layout, [tool.mcp-server], HPC dispatch, environments, CI, README sections
  template/             generic files shared verbatim by every server
  README.template.md    README skeleton
  new_server.py         scaffold a new server that passes the standard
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
| desc-mcp-server | HEP-KE/desc_mcp_server | analysis, cosmology | yes |
| cosmo-emulator-server | HEP-KE/cosmo-emulator-server | analysis, cosmology | yes |
| power-spectrum-server | HEP-KE/power-spectrum-server | analysis, cosmology | yes |
| gaia-data-server | HEP-KE/gaia-data-server | data, cosmology | yes |
| supernova-data-server | HEP-KE/supernova-data-server | data, cosmology | yes |
| galaxy-survey-data-server | HEP-KE/galaxy-survey-data-server | data, cosmology | yes |
| cmb-data-server | HEP-KE/cmb-data-server | data, cosmology | yes |
| weak-lensing-data-server | HEP-KE/weak-lensing-data-server | data, cosmology | yes |
| galaxy-cluster-data-server | HEP-KE/galaxy-cluster-data-server | data, cosmology | yes |
| lattice-qcd-server | nesar/lattice-qcd-server | analysis, nuclear-physics | no |
| bbn-server | nesar/bbn-server | analysis, trial, cosmology, nuclear-physics | yes |
| sterile-nu-bbn-server | nesar/sterile-nu-bbn-server | analysis, trial, particle-physics, cosmology | yes |
| inelastic-dm-server | nesar/inelastic-dm-server | analysis, trial, particle-physics | yes |
| science-starter-server | HEP-KE/science-starter-server | tutorial | no |
| server-toolkit | HEP-KE/server-toolkit | tutorial (library) | no |
| SLD data | hosted endpoint https://sld-nersc.scorrodi.dev/mcp (code: HEP-KE/sld-mcp) | data, particle-physics | hosted only |
| OpenCosmo Portal | endpoint only, https://cosmoexplorer.alcf.anl.gov/mcp | data, cosmology | hosted only |

Collaborators' servers are listed on the website by their hosted endpoint
only; their code is not checked out, synced or pushed from here (SLD,
maintained by scorrodi; OpenCosmo, maintained by michaelbuehlmann, is not
listed yet).

desc's experimental container work is the `containers` branch of
desc-mcp-server (`git switch containers`), not a separate folder.

`catalog.json` is the source of truth. Repos copied to new homes (README.txt)
keep their previous home in `also_at`; local checkouts call it the `legacy` remote.

## Everyday commands

System Python here is 3.9, so run the scripts with uv:

```bash
uv run --no-project --python 3.12 _standard/sync.py --check --all   # generic-file drift
uv run --no-project --python 3.12 _standard/audit.py --run-tests    # compliance + every server's tests
uv run --no-project --python 3.12 _standard/audit.py --write-catalog
uv run --no-project --python 3.12 _standard/build_site.py           # regenerate docs/
```

Add a new server (see `.claude/skills/hep-server-library/SKILL.md` for the full workflow):

```bash
uv run --no-project --python 3.12 _standard/new_server.py <topic>-server \
  --prefix <p> --title "<Title>" --tags analysis particle-physics [--hpc] --description "<one sentence>"
```

Set up one server:

```bash
cd supernova-data-server && uv sync --extra dev && ./run_server.sh
```

## Old locations

The servers used to live in `~/Projects/Tutorials/` and
`~/Projects/Tutorials/HEPKE/`. Those paths are now symlinks to the folders
here, so notebooks and scripts that use the old paths keep working. Remove
the symlinks once nothing refers to them.

## License

MIT — see [LICENSE](LICENSE). This covers the hub itself: the site,
`catalog.json`, and the reusable scaffolding under `_standard/`
(`new_server.py`, `sync.py`). Individual servers generated from the template
carry their own MIT LICENSE in their own repositories.

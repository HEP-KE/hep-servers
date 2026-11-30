Making a list of multiple MCP servers we have worked on (across multiple projects, different maintainers as well). This is an attempt to organize the library of MCP servers. 


Goal-1: to consolidate local servers in this location. Many of these servers are locally present (for instance, in /Users/nesar/Projects/Tutorials/HEPKE/ or /Users/nesar/Projects/Tutorials/) , but we need to move everything here in this folder to keep them organized. 

Goal-2: I also want to make sure there is some uniformity in the MCP servers that I am maintaining myself. I have tried to keep them similar as much as possible but I want to make a better job of keeping the file structure similar. You task it to use see the overall structure of the MCP servers, clean up and test them (also include enough CI/CD tests). They should all have server-side skills. If HPC-compatibility is needed (via IRI/Globus), they should all have similar implementations and interfaces. They should all have their own python enviornments. Similar README files too. I also want some of the MCP servers to move to a new GitHub repository and I have made notes of those below too. 

Goal-3: to make a webpage like: https://hep-ke.github.io/hep-genesis-releases/
(same theme), similar style. This is for public to install these servers. The webpage should have links to different MCP servers, show ways to include them in hep-genesis-agent / claude-code / claude-desktop / claude-science / codex / chatgpt / antigravity etc. I also want to "tag" these MCP servers. Some are data focussed, some are analysis focussed. Some are more "trial". Some are in Cosmology, some are in Physics, some are more "tutorial" type. Some are HPC-compatible. 



All the servers:


https://github.com/nesar/desc_mcp_server (cosmology/HPC compatible) --- copy this code https://github.com/HEP-KE
https://github.com/nesar/bbn-mcp-server (trial/HPC compatible)
https://github.com/nesar/lattice-mcp-server (analysis/cosmology)
https://github.com/HEP-KE/spectra-mcp-server (analysis/cosmology)
https://github.com/HEP-KE/gaia-mcp-server (data/cosmology)
https://github.com/HEP-KE/cosmic_emulator_server (analysis/cosmology)

https://github.com/HEP-KE/science-mcp-server-starter (tutorial)
https://github.com/nesar-ai-assistant/mcp-server-toolkit (tutorial) --- copy this code https://github.com/HEP-KE

https://github.com/nesar-ai-assistant/sn-mcp-server (data/cosmology) --- copy this code https://github.com/HEP-KE
https://github.com/nesar-ai-assistant/galaxy-surveys-mcp-server (data/cosmology) --- copy this code https://github.com/HEP-KE
https://github.com/nesar-ai-assistant/cmb-data-mcp-server (data/cosmology) --- copy this code https://github.com/HEP-KE
https://github.com/nesar-ai-assistant/weak-lensing-mcp-server (data/cosmology) --- copy this code https://github.com/HEP-KE
https://github.com/nesar-ai-assistant/clusters-mcp-server (data/cosmology) --- copy this code https://github.com/HEP-KE
https://github.com/nesar-ai-assistant/inelastic-dm-server (analysis/trial) --- copy this code https://github.com/nesar
https://github.com/nesar-ai-assistant/bbn-mcp-server (analysis/trial) --- copy this code https://github.com/nesar
https://github.com/nesar-ai-assistant/sterile-nu-bbn-server (analysis/trial) --- copy this code https://github.com/nesar

https://github.com/HEP-KE/sld-mcp (https://sld-nersc.scorrodi.dev/mcp) 
https://cosmoexplorer.alcf.anl.gov/mcp (just an endpoint, code is not available)










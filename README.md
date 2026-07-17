# Whisper for Hermes (Nous Research)

Give a Hermes agent a real, routable, verifiable Whisper network identity - and, with a key,
source-bind its host egress to a Whisper `/128`.

<!-- STATUS -->
> **Status: ⚪ Staged** - no one-command registry install yet; the adapter's REAL add-step (a config snippet or a manual UI step) is shipped and documented in the channel's README. Rolling out one-command installs channel by channel. The MCP recipe (config-recipe.yaml → ~/.hermes/config.yaml) is proven end-to-end on Hermes v0.18.2; the native Python plugin is fixed and pending a packaged publish.
<!-- /STATUS -->

## Add it - MCP recipe (works today, proven end-to-end)

Hermes speaks MCP natively. Add the block from [`config-recipe.yaml`](./config-recipe.yaml) to
`~/.hermes/config.yaml` under `mcp_servers` and restart - Hermes auto-registers each tool as
`mcp_whisper_<tool>`:

```yaml
mcp_servers:
  whisper:
    command: whisper
    args: ["mcp"]
```

This route is proven end-to-end on self-hosted Hermes (keyless verify + the keyed control/egress
tools, `/128` egress, a real agent loop routing a call to `whisper_verify`). With a current CLI
(v0.130.0+) the keyed surface also includes the whisper.security graph tools (below).

## Native Python plugin (staged)

The `whisper-sec/whisper-hermes` package (this directory) registers the same tools via Hermes'
plugin API and brings egress up at load. It is fixed and pending a packaged publish - until then,
use the MCP recipe above.

**Prerequisite (both paths):** the `whisper` CLI on your PATH
(`curl -fsSL https://get.whisper.online | sh`).

## Two-tier (auth optional)

- **No key:** `whisper_verify` / `whisper_rdap` - verify whether any address or hostname is a real
  Whisper agent, and whose (2 tools).
- **With your key:** the full control plane (`whisper_register`, `whisper_list`, `whisper_policy`,
  `whisper_logs`, `whisper_revoke`, `whisper_egress_config`), `/128` egress, plus the
  whisper.security graph tools: `whisper_graph_query` (raw Cypher) and one tool per catalog
  recipe (`whisper_identify`, `whisper_assess`, `whisper_typosquat`, ... 29 in all).

## Query the security graph

The keyed surface carries the [whisper.security](https://www.whisper.security) graph - 7.4B nodes
(hostnames, IPs, ASNs, certs, threat intel), the same graph the Whisper resolver consults on every
lookup. `whisper_graph_query` runs raw parameterised Cypher; each catalog recipe is its own tool.
Just ask Hermes:

> Run whisper_assess on 8.8.8.8 and tell me its threat posture.

Docs: https://www.whisper.security/docs (the raw Cypher API:
https://www.whisper.security/docs/cypher-api).

> **Giving the recipe your key:** Hermes does **not** forward your shell environment to MCP
> subprocesses, so `export WHISPER_API_KEY=…` alone stays at the 2 keyless tools. Unlock the keyed
> tier either by running `whisper login` once (a key file the CLI reads), **or** by adding an
> `env:` block to the server in `config-recipe.yaml`.

## How it works

`schemas.py` mirrors the live `whisper mcp` tool list (so the surface tracks your key state), and
`tools.py` forwards each call to the CLI's MCP server via `_bridge.py` - one mechanism, no
re-implemented protocol. Egress is `whisper connect --ensure` (idempotent, non-blocking).

## Prove the egress

```
whisper run curl -s https://api64.ipify.org    # prints the agent's /128
dig -x <that /128>                              # reverse-DNS -> the agent's Whisper hostname
```

Learn more: https://whisper.online

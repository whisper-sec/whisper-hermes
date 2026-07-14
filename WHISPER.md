# Whisper: agent identity on the wire, and the security graph

Whisper gives an AI agent a **real network identity**: a routable IPv6 `/128` it
egresses from, that reverse-DNS, RDAP, DANE and DNSSEC all resolve back to it, so any
peer can verify *who* an agent is, and an operator can govern *what* it may reach. The same
platform also lets you **query the whisper.security graph**: 3.67B nodes and 30.8B relationships
of live internet infrastructure, with 3.86M threat indicators.

This context tells you how to use the Whisper tools that are available in this session.

## Two tiers (auth is optional)

- **Keyless, works for everyone, no API key.** Verify whether any address or hostname is a
  real Whisper agent (and whose), look up the RDAP registration for a `/128`, and assess or
  identify any host against the security graph. Use this to check a peer or an indicator before
  trusting it.
- **Keyed, unlocks with a Whisper API key** (`WHISPER_API_KEY` in the environment, or
  `whisper login` once on the machine). Adds the full control plane: mint a named agent and
  get its routable `/128`, list your agents, set DNS resolver policy, read activity logs, revoke,
  and get the ready-to-run egress config. It lets this project **egress from its `/128`**, and it
  unlocks raw Cypher plus the full recipe library over the graph.

## Tools

Keyless (always):
- `whisper_verify`: is `<address|fqdn>` a real Whisper agent, and whose? Returns a JSON verdict.
- `whisper_rdap`: RDAP for a Whisper `/128` (who operates it, since when, under which tenant).

Keyed (with a key):
- `whisper_register`: mint a named agent, a human name in, a routable `/128` plus DNS name out.
- `whisper_list`: your agents (name, `/128`, DNS name, state).
- `whisper_policy`: read (no args) or set (`block`/`allow`/`default`) your resolver policy.
- `whisper_logs`: recent DNS / connection / allocation activity, filterable by agent and window.
- `whisper_revoke`: irreversibly tear an agent down.
- `whisper_egress_config`: the exact proxy endpoints, env, and `whisper connect`/`whisper run`
  commands to run a workload FROM an agent's `/128`.

## Egress (routing traffic through a /128)

The identity tools run in-chat, but a chat tool cannot hold a network tunnel open. To make a
workload's traffic *leave* from a Whisper `/128`:

```
whisper connect            # bring up a local proxy bound to your agent's /128 (holds open)
whisper run <command>      # run ONE command with egress wired in, no held-open terminal
whisper run curl -s https://api64.ipify.org   # prints the agent's /128 when egress is live
```

Verify externally that traffic really sourced from the identity:

```
dig -x <the /128>          # reverse-DNS PTR to the agent's Whisper hostname
```

Or call `whisper_rdap` on the `/128` for the registration record.

## Query the security graph

Beyond identity, Whisper exposes the **whisper.security graph** over a single public endpoint. No
MCP tool is required: any host with a shell can POST to it. This is the crown jewel, the same graph
that powers the threat posture behind `whisper_verify`.

```
POST https://graph.whisper.security/api/query
content-type: application/json
{"query":"<cypher>","parameters":{}}            ->  {columns, rows, statistics}
```

Add `-H "X-API-Key: $WHISPER_API_KEY"` for the keyed tier. Two tiers again:

- **Keyless enrichment procedures** (answer with no key, up to a small taste cap of about 100 rows
  per window): `CALL whisper.assess([$v])`, `whisper.identify([$v])`, `whisper.explain($v)`,
  `whisper.variants($v)`, `whisper.walk($v)`, `whisper.origins($v)`, `whisper.history($v)`,
  and `CALL db.schema()`. Assess or identify ANY host, IP, or domain before you trust it.
- **Keyed raw Cypher and the full recipe library.** With a key, run arbitrary read Cypher over the
  whole graph, and run the named recipes. Multi-step `flow` recipes stream from
  `POST https://console.whisper.security/api/gallery/run` with body `{"slug":"<id>","inputs":{},"params":{}}`
  as Server-Sent Events (keyed only).

The named recipes (attack-surface, indicator, infrastructure-mapping, typosquat,
bgp-hijack-exposure, and more) are catalogued in this adapter's `recipes.json`, each with its
Cypher or slug, access tier, and doc link. In a session with slash commands, use `/whisper:assess`
for the keyless posture check and `/whisper:graph` for the full recipe + Cypher surface.

Graph docs: https://www.whisper.security/docs/whisper-graph/procedures ,
https://www.whisper.security/docs/cypher-api , https://www.whisper.security/docs/recipes

## Good defaults

- Prefer **verify before trust**: when handed a peer address/hostname, run `whisper_verify`; when
  handed any host or indicator, `CALL whisper.assess([$v])` for its posture.
- Every agent has a **human name** (`whisper_register` requires one), pick a memorable one.
- Resolver policy is per-tenant; read it first (`whisper_policy` with no args) before changing it.
- `whisper_revoke` has no undo, list first, confirm the exact agent.
- Read graph results honestly: `no-data` is not "safe", and cite the columns and rowCount you got.

Learn more: https://whisper.online and https://www.whisper.security/docs

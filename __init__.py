# SPDX-License-Identifier: MIT
# Copyright (c) 2026 viaGraph B.V. (Whisper Security)
#
# Whisper Hermes plugin entry point. `register(agent)` wires the live Whisper tool surface into
# Hermes and brings egress up (keyed) at load. Two-tier: keyless verify/RDAP for everyone; the
# full control plane + /128 egress with a Whisper API key (WHISPER_API_KEY in Hermes' environment
# or `whisper login`).

from typing import Any

from . import _bridge, schemas, tools


def register(agent: Any) -> None:
    """Called by Hermes on `hermes plugins install ... --enable` / at startup.

    Registers each tool the CLI advertises for the current key state, and best-effort brings the
    host's egress up through the agent's /128 when a key is present. Defensive throughout: a
    missing CLI or unreachable control plane degrades to "no tools registered", never a crash.
    """
    for spec in schemas.tool_schemas():
        name = spec["name"]

        def _make_handler(tool_name: str):
            def _handler(**kwargs: Any) -> str:
                return tools.handle(tool_name, kwargs)
            return _handler

        # Hermes' real signature is register_tool(name, toolset, schema, handler, description=...).
        # The JSON-schema goes in `schema` (NOT `parameters`), and every tool needs a `toolset`.
        agent.register_tool(
            name=name,
            toolset="whisper",
            schema=spec["parameters"],
            handler=_make_handler(name),
            description=spec["description"],
        )

    _bridge.ensure_egress()


# Some Hermes builds import a module-level manifest name; expose it for convenience.
PLUGIN_NAME = "whisper"

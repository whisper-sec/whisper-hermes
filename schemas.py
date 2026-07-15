# SPDX-License-Identifier: MIT
# Copyright (c) 2026 viaGraph B.V. (Whisper Security)
#
# Tool schemas for the Hermes plugin. We derive them from the LIVE `whisper mcp` surface so the
# schemas never drift from the CLI: keyless clients get the 2 verify tools, keyed clients get the
# full surface (control + egress + the whisper.security graph tools). This is the single source
# of truth for what Hermes advertises.

from typing import Any, Dict, List

from . import _bridge


def tool_schemas() -> List[Dict[str, Any]]:
    """Return Hermes-shaped tool descriptors mirrored from `whisper mcp` tools/list."""
    schemas: List[Dict[str, Any]] = []
    try:
        for t in _bridge.list_tools():
            schemas.append({
                "name": t["name"],
                "description": t.get("description", ""),
                "parameters": t.get("inputSchema", {"type": "object"}),
            })
    except Exception:
        # Control plane unreachable - advertise nothing rather than broken tools.
        return []
    return schemas

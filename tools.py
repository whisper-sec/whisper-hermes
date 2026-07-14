# SPDX-License-Identifier: MIT
# Copyright (c) 2026 viaGraph B.V. (Whisper Security)
#
# Tool handlers for the Hermes plugin. Each handler forwards to the corresponding `whisper mcp`
# tool via the stdio bridge. Keyless verify/RDAP work with no key; the control + egress tools
# return a clear "needs a key" message from the CLI when no credential resolves (never an opaque
# failure) - the Robustness Principle.

from typing import Any, Dict

from . import _bridge


def handle(name: str, arguments: Dict[str, Any]) -> str:
    """Dispatch a Hermes tool call to `whisper mcp`."""
    return _bridge.call_tool(name, arguments or {})

# SPDX-License-Identifier: MIT
# Copyright (c) 2026 viaGraph B.V. (Whisper Security)
#
# A tiny, dependency-free stdio bridge to `whisper mcp` (newline-delimited JSON-RPC 2.0). The
# Hermes plugin registers the live Whisper tool surface (2 verify tools keyless; the full
# control + egress + security-graph surface with a key) and forwards calls here - one
# mechanism, no re-implemented Whisper protocol.

import json
import os
import shutil
import subprocess
from typing import Any, Dict, List

_CMD = "whisper"
_INIT = {"jsonrpc": "2.0", "id": "init", "method": "initialize",
         "params": {"protocolVersion": "2024-11-05"}}
_INITIALIZED = {"jsonrpc": "2.0", "method": "notifications/initialized"}


def on_path() -> bool:
    return shutil.which(_CMD) is not None


def has_key() -> bool:
    """A Whisper key is present iff WHISPER_API_KEY is set OR the `whisper login` key file exists.

    (`whisper whoami` is not a command - never shell it.)
    """
    if (os.environ.get("WHISPER_API_KEY") or "").strip():
        return True
    cfg = os.environ.get("XDG_CONFIG_HOME") or os.path.join(os.path.expanduser("~"), ".config")
    return os.path.isfile(os.path.join(cfg, "whisper-ns", "key"))


def _rpc(requests: List[Dict[str, Any]]) -> Dict[str, Any]:
    if not on_path():
        raise RuntimeError("whisper CLI not on PATH - install: https://get.whisper.online")
    payload = "".join(json.dumps(r) + "\n" for r in requests)
    proc = subprocess.run([_CMD, "mcp"], input=payload, text=True,
                          stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    out: Dict[str, Any] = {}
    for line in proc.stdout.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            continue
        if msg.get("id") is not None:
            out[msg["id"]] = msg
    return out


def list_tools() -> List[Dict[str, Any]]:
    r = _rpc([_INIT, _INITIALIZED, {"jsonrpc": "2.0", "id": "list", "method": "tools/list"}])
    return r.get("list", {}).get("result", {}).get("tools", [])


def call_tool(name: str, args: Dict[str, Any]) -> str:
    r = _rpc([_INIT, _INITIALIZED, {"jsonrpc": "2.0", "id": "call", "method": "tools/call",
                                    "params": {"name": name, "arguments": args or {}}}])
    res = r.get("call", {}).get("result")
    if not res:
        raise RuntimeError(f"no result from whisper tool {name}")
    text = "\n".join(c.get("text", "") for c in res.get("content", []))
    if res.get("isError"):
        raise RuntimeError(text or f"whisper tool {name} failed")
    return text


def ensure_egress() -> None:
    """Best-effort, keyed, non-blocking egress bring-up."""
    if not has_key():
        return
    subprocess.run([_CMD, "connect", "--ensure", "--quiet"],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

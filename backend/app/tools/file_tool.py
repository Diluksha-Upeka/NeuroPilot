"""
File utility tool – read / write / list small workspace artefacts.

Useful when the agent needs to persist intermediate results or
return downloadable files to the frontend.
"""

from __future__ import annotations

import base64
import os
from pathlib import Path
from typing import Any, Dict

from app.tools.base import BaseTool

_WORKSPACE = Path(__file__).resolve().parent.parent.parent / "workspace"
_WORKSPACE.mkdir(exist_ok=True)

_MAX_READ_BYTES = 500_000  # prevent reading huge files into context


class FileTool(BaseTool):

    name = "file_tool"
    description = (
        "Read, write, or list files in the agent workspace. "
        "Input: {'action': 'read'|'write'|'list', 'path': '<relative path>', 'content': '<text>'} "
        "For 'write', provide 'content'. For 'list', 'path' is optional (defaults to root). "
        "Returns file content or confirmation."
    )

    async def run(self, params: Dict[str, Any]) -> str:
        action = params.get("action", "list")
        rel_path = params.get("path", "")
        content = params.get("content", "")

        # Prevent directory traversal
        safe = (_WORKSPACE / rel_path).resolve()
        if not str(safe).startswith(str(_WORKSPACE)):
            return "Error: path escapes workspace boundary."

        if action == "list":
            target = safe if safe.is_dir() else _WORKSPACE
            entries = sorted(os.listdir(target))
            return "\n".join(entries) if entries else "(empty directory)"

        if action == "read":
            if not safe.is_file():
                return f"Error: '{rel_path}' not found."
            data = safe.read_bytes()[:_MAX_READ_BYTES]
            try:
                return data.decode("utf-8")
            except UnicodeDecodeError:
                return f"(binary file, {len(data)} bytes) base64: {base64.b64encode(data).decode()}"

        if action == "write":
            safe.parent.mkdir(parents=True, exist_ok=True)
            safe.write_text(content, encoding="utf-8")
            return f"Written {len(content)} chars to {rel_path}"

        return f"Error: unknown action '{action}'. Use read/write/list."

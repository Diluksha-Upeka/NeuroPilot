"""
Sandboxed Python execution tool.

Executes arbitrary Python code in a restricted subprocess,
captures stdout/stderr, and returns the output.

Security note: In production, run this inside a container / gVisor sandbox.
The subprocess approach with timeouts is a reasonable starting point.
"""

from __future__ import annotations

import asyncio
import textwrap
from typing import Any, Dict

from app.tools.base import BaseTool

_TIMEOUT_SECONDS = 30


class PythonTool(BaseTool):

    name = "python_repl"
    description = (
        "Execute Python code and return stdout. "
        "Input: {'code': '<python code>'}. "
        "Use this for calculations, data processing, or chart generation. "
        "To create a chart, save it as a base64 PNG string and print it."
    )

    async def run(self, params: Dict[str, Any]) -> str:
        code = params.get("code", "")
        if not code:
            return "Error: 'code' parameter is required."

        # Wrap user code so we capture exceptions gracefully
        wrapped = textwrap.dedent(f"""\
import sys, io, traceback
_buf = io.StringIO()
sys.stdout = _buf
try:
{textwrap.indent(code, '    ')}
except Exception:
    traceback.print_exc(file=_buf)
finally:
    sys.stdout = sys.__stdout__
    print(_buf.getvalue(), end='')
""")

        try:
            proc = await asyncio.create_subprocess_exec(
                "python", "-c", wrapped,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            stdout, stderr = await asyncio.wait_for(
                proc.communicate(), timeout=_TIMEOUT_SECONDS
            )
            output = stdout.decode("utf-8", errors="replace").strip()
            err = stderr.decode("utf-8", errors="replace").strip()

            if err and not output:
                return f"Stderr:\n{err}"
            if err:
                return f"{output}\n\n[stderr]: {err}"
            return output or "(no output)"

        except asyncio.TimeoutError:
            proc.kill()  # type: ignore[union-attr]
            return f"Error: Code execution timed out after {_TIMEOUT_SECONDS}s."

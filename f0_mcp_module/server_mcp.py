"""MCP server exposing f0 function block as tools/resources.

Tools:
  - generate_randoms(n: int = 5, output_folder?: str)
  - read_data(path?: str)
  - print_data(path?: str)
  - get_abstract_expression()

Resources:
  - data://data.csv

Run (stdio transport):
  python -m f0_mcp.server_mcp
"""

from __future__ import annotations

import asyncio
import os
from typing import List, Optional

from f0 import lib as f0lib

# Prefer the official MCP SDK. Fall back stubs if not available for import-time safety.
try:
    from mcp.server import Server
    from mcp.server.stdio import stdio_server
except Exception:  # pragma: no cover - allows importing without SDK installed
    Server = None  # type: ignore
    stdio_server = None  # type: ignore


SERVER_NAME = "f0-MCP-Server"
DEFAULT_DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
DEFAULT_CSV_PATH = os.path.join(DEFAULT_DATA_DIR, "data.csv")


def _ensure_default_dir() -> None:
    os.makedirs(DEFAULT_DATA_DIR, exist_ok=True)


def _resolve_csv_path(path: Optional[str]) -> str:
    if path:
        return os.path.abspath(path)
    _ensure_default_dir()
    return DEFAULT_CSV_PATH


def _validate_non_negative_int(n: int) -> None:
    if not isinstance(n, int):
        raise ValueError("n must be an integer")
    if n < 0:
        raise ValueError("n must be non-negative")


# ---------- Tool implementations (pure functions) ----------

def tool_generate_randoms(n: int = f0lib.DEFAULT_COUNT, output_folder: Optional[str] = None) -> str:
    _validate_non_negative_int(n)
    out_dir = output_folder or DEFAULT_DATA_DIR
    numbers = f0lib.generate_random_numbers(n)
    csv_path = f0lib.save_numbers_csv(numbers, out_dir)
    return f"Saved CSV: {os.path.abspath(csv_path)} (count={len(numbers)})"


def tool_read_data(path: Optional[str] = None) -> List[int]:
    csv_path = _resolve_csv_path(path)
    return f0lib.load_numbers_csv(csv_path)


def tool_print_data(path: Optional[str] = None) -> List[int]:
    # For MCP, return the values so clients can render; avoid direct stdout printing here.
    return tool_read_data(path)


def tool_get_abstract_expression() -> str:
    # Keep consistent with existing f0/func.txt representation
    return "y=f0()"


# ---------- MCP Server wiring ----------

async def _run_stdio_server() -> None:
    if Server is None or stdio_server is None:  # pragma: no cover
        raise RuntimeError(
            "MCP SDK (modelcontextprotocol) is not installed. Install from f0_mcp/requirements.txt"
        )

    server = Server(SERVER_NAME)

    @server.tool()
    async def generate_randoms(n: int = f0lib.DEFAULT_COUNT, output_folder: Optional[str] = None) -> str:
        return tool_generate_randoms(n=n, output_folder=output_folder)

    @server.tool()
    async def read_data(path: Optional[str] = None) -> List[int]:
        return tool_read_data(path=path)

    @server.tool()
    async def print_data(path: Optional[str] = None) -> List[int]:
        return tool_print_data(path=path)

    @server.tool()
    async def get_abstract_expression() -> str:
        return tool_get_abstract_expression()

    # Resource: data://data.csv
    @server.resource("data://data.csv")
    async def data_resource() -> str:
        csv_path = _resolve_csv_path(None)
        if not os.path.exists(csv_path):
            return ""  # empty content if not generated yet
        with open(csv_path, "r", encoding="utf-8") as f:
            return f.read()

    async with stdio_server() as (read, write):
        await server.run(read, write)


def main() -> None:
    _ensure_default_dir()
    asyncio.run(_run_stdio_server())


if __name__ == "__main__":
    main()


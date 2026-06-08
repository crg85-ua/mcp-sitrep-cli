import json
from collections.abc import Callable
from typing import Any

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client
from mcp_sitrep.config import settings


class MCPConnectionError(Exception):
    def __init__(self, server_url: str, original: Exception):
        super().__init__(f"No se pudo conectar al servidor MCP en {server_url}")
        self.server_url = server_url
        self.original = original


async def list_mcp_tools() -> list[dict[str, Any]]:
    """Conecta al servidor MCP y devuelve la lista de tools con su esquema de parámetros."""
    try:
        async with streamablehttp_client(settings.mcp.mcp_endpoint) as (read, write, _):
            async with ClientSession(read, write) as session:
                await session.initialize()
                result = await session.list_tools()
                return [
                    {
                        "name": tool.name,
                        "description": tool.description or "",
                        "input_schema": tool.inputSchema or {},
                    }
                    for tool in result.tools
                ]
    except Exception as exc:
        raise MCPConnectionError(settings.mcp.mcp_endpoint, exc) from exc

async def call_tool_via_mcp(
    tool_name: str,
    arguments: dict[str, Any],
    on_initialized: Callable | None = None,
) -> dict[str, Any]:
    """Conecta al servidor usando el protocolo MCP y ejecuta una herramienta."""
    try:
        async with streamablehttp_client(settings.mcp.mcp_endpoint) as (read, write, _):
            async with ClientSession(read, write) as session:
                init_result = await session.initialize()
                if on_initialized is not None:
                    on_initialized(init_result)
                result = await session.call_tool(tool_name, arguments)
                if result.isError:
                    error_text = result.content[0].text if result.content else "Error desconocido"
                    raise MCPConnectionError(settings.mcp.mcp_endpoint, Exception(error_text))
                if result.content and hasattr(result.content[0], "text"):
                    return json.loads(result.content[0].text)
                return {}
    except MCPConnectionError:
        raise
    except Exception as exc:
        raise MCPConnectionError(settings.mcp.mcp_endpoint, exc) from exc


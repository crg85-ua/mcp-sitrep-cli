import json
from collections.abc import Callable
from typing import Any, Optional

import httpx
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

from mcp_sitrep.config import settings


class MCPConnectionError(Exception):
    def __init__(self, server_url: str, original: Exception):
        super().__init__(f"No se pudo conectar al servidor MCP en {server_url}")
        self.server_url = server_url
        self.original = original


async def _post(url: str, payload: dict[str, Any]) -> dict[str, Any]:
    try:
        async with httpx.AsyncClient(timeout=settings.mcp.timeout) as client:
            response = await client.post(url, json=payload)
            response.raise_for_status()
            return response.json()
    except (httpx.ConnectError, httpx.TimeoutException, httpx.TransportError) as exc:
        raise MCPConnectionError(url, exc) from exc
    except Exception as exc:
        raise MCPConnectionError(url, exc) from exc


async def call_weather(
    id_espacio: str,
    include_safety_recommendations: bool,
    include_trend_analysis: bool,
) -> dict[str, Any]:
    return await _post(settings.mcp.weather_tool, {
        "idEspacio": id_espacio,
        "includeSafetyRecommendations": include_safety_recommendations,
        "includeTrendAnalysis": include_trend_analysis,
    })


async def call_occupancy(
    id_espacio: str,
    include_alerts: bool,
) -> dict[str, Any]:
    return await _post(settings.mcp.occupancy_tool, {
        "idEspacio": id_espacio,
        "includeAlerts": include_alerts,
    })


async def call_parking(
    id_espacio: str,
    fecha: Optional[str],
) -> dict[str, Any]:
    return await _post(settings.mcp.parking_tool, {
        "idEspacio": id_espacio,
        "fecha": fecha,
    })


# --- Llamadas via protocolo MCP (Streamable HTTP Transport) ---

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


async def call_weather_mcp(
    id_espacio: str,
    include_safety_recommendations: bool,
    include_trend_analysis: bool,
    on_initialized: Callable | None = None,
) -> dict[str, Any]:
    return await call_tool_via_mcp("get_weather_analysis_with_ai", {
        "idEspacio": id_espacio,
        "includeSafetyRecommendations": include_safety_recommendations,
        "includeTrendAnalysis": include_trend_analysis,
    }, on_initialized=on_initialized)


async def call_occupancy_mcp(
    id_espacio: str,
    include_alerts: bool,
    on_initialized: Callable | None = None,
) -> dict[str, Any]:
    return await call_tool_via_mcp("get_occupancy_analysis_with_ai", {
        "idEspacio": id_espacio,
        "includeAlerts": include_alerts,
    }, on_initialized=on_initialized)


async def call_parking_mcp(
    id_espacio: str,
    fecha: Optional[str],
    on_initialized: Callable | None = None,
) -> dict[str, Any]:
    return await call_tool_via_mcp("get_parking_analysis_with_ai", {
        "idEspacio": id_espacio,
        "fecha": fecha,
    }, on_initialized=on_initialized)

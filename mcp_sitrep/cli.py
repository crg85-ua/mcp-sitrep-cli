import questionary

from mcp_sitrep import display, gemini
from mcp_sitrep.client import (
    MCPConnectionError,
    call_occupancy,
    call_occupancy_mcp,
    call_parking,
    call_parking_mcp,
    call_weather,
    call_weather_mcp,
    list_mcp_tools,
)

OPTION_WEATHER = "GetWeatherAnalysisWithAI — Análisis meteorológico"
OPTION_OCCUPANCY = "GetOccupancyAnalysisWithAI — Análisis de aforo"
OPTION_PARKING = "GetParkingAnalysisWithAI — Análisis de aparcamiento"
OPTION_WEATHER_MCP = "get_weather_analysis_with_ai (vía MCP) — Análisis meteorológico"
OPTION_OCCUPANCY_MCP = "get_occupancy_analysis_with_ai (vía MCP) — Análisis de aforo"
OPTION_PARKING_MCP = "get_parking_analysis_with_ai (vía MCP) — Análisis de aparcamiento"
OPTION_LIST_TOOLS = "Listar tools del servidor (MCP)"
OPTION_EXIT = "Salir"


async def _ask_id_espacio() -> str | None:
    raw = await questionary.text("idEspacio:").ask_async()
    if raw is None:
        return None
    value = raw.strip()
    if value == "":
        display.show_required_field_error("idEspacio")
        return None
    return value


async def _run_weather() -> None:
    id_espacio = await _ask_id_espacio()
    if id_espacio is None:
        return

    include_safety = await questionary.confirm(
        "¿Incluir recomendaciones de seguridad? (includeSafetyRecommendations)",
        default=True,
    ).ask_async()
    if include_safety is None:
        return

    include_trend = await questionary.confirm(
        "¿Incluir análisis de tendencias? (includeTrendAnalysis)",
        default=True,
    ).ask_async()
    if include_trend is None:
        return

    display.show_info("Llamando a get_weather_analysis_with_ai...")
    try:
        result = await call_weather(
            id_espacio=id_espacio,
            include_safety_recommendations=include_safety,
            include_trend_analysis=include_trend,
        )
        display.show_result("get_weather_analysis_with_ai", result)
        display.show_info("Interpretando respuesta con Gemini...")
        interpretation = await gemini.interpret_response("get_weather_analysis_with_ai", result)
        display.show_natural_response("get_weather_analysis_with_ai", interpretation)
    except MCPConnectionError as exc:
        display.show_connection_error(exc.server_url)


async def _run_occupancy() -> None:
    id_espacio = await _ask_id_espacio()
    if id_espacio is None:
        return

    include_alerts = await questionary.confirm(
        "¿Incluir alertas y recomendaciones operativas? (includeAlerts)",
        default=True,
    ).ask_async()
    if include_alerts is None:
        return

    display.show_info("Llamando a get_occupancy_analysis_with_ai...")
    try:
        result = await call_occupancy(
            id_espacio=id_espacio,
            include_alerts=include_alerts,
        )
        display.show_result("get_occupancy_analysis_with_ai", result)
        display.show_info("Interpretando respuesta con Gemini...")
        interpretation = await gemini.interpret_response("get_occupancy_analysis_with_ai", result)
        display.show_natural_response("get_occupancy_analysis_with_ai", interpretation)
    except MCPConnectionError as exc:
        display.show_connection_error(exc.server_url)


async def _run_parking() -> None:
    id_espacio = await _ask_id_espacio()
    if id_espacio is None:
        return

    fecha_raw = await questionary.text(
        "fecha (formato dd-MM-yyyy, dejar en blanco para usar la fecha actual):",
        default="",
    ).ask_async()
    if fecha_raw is None:
        return

    fecha = fecha_raw.strip() or None

    display.show_info("Llamando a get_parking_analysis_with_ai...")
    try:
        result = await call_parking(id_espacio=id_espacio, fecha=fecha)
        display.show_result("get_parking_analysis_with_ai", result)
        display.show_info("Interpretando respuesta con Gemini...")
        interpretation = await gemini.interpret_response("get_parking_analysis_with_ai", result)
        display.show_natural_response("get_parking_analysis_with_ai", interpretation)
    except MCPConnectionError as exc:
        display.show_connection_error(exc.server_url)


async def _run_weather_mcp() -> None:
    id_espacio = await _ask_id_espacio()
    if id_espacio is None:
        return

    include_safety = await questionary.confirm(
        "¿Incluir recomendaciones de seguridad? (includeSafetyRecommendations)",
        default=True,
    ).ask_async()
    if include_safety is None:
        return

    include_trend = await questionary.confirm(
        "¿Incluir análisis de tendencias? (includeTrendAnalysis)",
        default=True,
    ).ask_async()
    if include_trend is None:
        return

    display.show_info("Conectando al servidor vía protocolo MCP...")
    try:
        result = await call_weather_mcp(
            id_espacio=id_espacio,
            include_safety_recommendations=include_safety,
            include_trend_analysis=include_trend,
            on_initialized=display.show_mcp_handshake,
        )
        display.show_result("get_weather_analysis_with_ai", result)
        display.show_info("Interpretando respuesta con Gemini...")
        interpretation = await gemini.interpret_response("get_weather_analysis_with_ai", result)
        display.show_natural_response("get_weather_analysis_with_ai", interpretation)
    except MCPConnectionError as exc:
        display.show_connection_error(exc.server_url)


async def _run_occupancy_mcp() -> None:
    id_espacio = await _ask_id_espacio()
    if id_espacio is None:
        return

    include_alerts = await questionary.confirm(
        "¿Incluir alertas y recomendaciones operativas? (includeAlerts)",
        default=True,
    ).ask_async()
    if include_alerts is None:
        return

    display.show_info("Conectando al servidor vía protocolo MCP...")
    try:
        result = await call_occupancy_mcp(
            id_espacio=id_espacio,
            include_alerts=include_alerts,
            on_initialized=display.show_mcp_handshake,
        )
        display.show_result("get_occupancy_analysis_with_ai", result)
        display.show_info("Interpretando respuesta con Gemini...")
        interpretation = await gemini.interpret_response("get_occupancy_analysis_with_ai", result)
        display.show_natural_response("get_occupancy_analysis_with_ai", interpretation)
    except MCPConnectionError as exc:
        display.show_connection_error(exc.server_url)


async def _run_parking_mcp() -> None:
    id_espacio = await _ask_id_espacio()
    if id_espacio is None:
        return

    fecha_raw = await questionary.text(
        "fecha (formato dd-MM-yyyy, dejar en blanco para usar la fecha actual):",
        default="",
    ).ask_async()
    if fecha_raw is None:
        return

    fecha = fecha_raw.strip() or None

    display.show_info("Conectando al servidor vía protocolo MCP...")
    try:
        result = await call_parking_mcp(
            id_espacio=id_espacio,
            fecha=fecha,
            on_initialized=display.show_mcp_handshake,
        )
        display.show_result("get_parking_analysis_with_ai", result)
        display.show_info("Interpretando respuesta con Gemini...")
        interpretation = await gemini.interpret_response("get_parking_analysis_with_ai", result)
        display.show_natural_response("get_parking_analysis_with_ai", interpretation)
    except MCPConnectionError as exc:
        display.show_connection_error(exc.server_url)


async def run_cli() -> None:
    display.show_startup_banner("mcp-sitrep-cli")

    while True:
        choice = await questionary.select(
            "¿Qué herramienta quieres ejecutar?",
            choices=[
                # OPTION_WEATHER,
                # OPTION_OCCUPANCY,
                # OPTION_PARKING,
                OPTION_WEATHER_MCP,
                OPTION_OCCUPANCY_MCP,
                OPTION_PARKING_MCP,
                OPTION_LIST_TOOLS,
                OPTION_EXIT,
            ],
        ).ask_async()

        if choice is None or choice == OPTION_EXIT:
            display.show_goodbye()
            return

        if choice == OPTION_WEATHER:
            await _run_weather()
        elif choice == OPTION_OCCUPANCY:
            await _run_occupancy()
        elif choice == OPTION_PARKING:
            await _run_parking()
        elif choice == OPTION_WEATHER_MCP:
            await _run_weather_mcp()
        elif choice == OPTION_OCCUPANCY_MCP:
            await _run_occupancy_mcp()
        elif choice == OPTION_PARKING_MCP:
            await _run_parking_mcp()
        elif choice == OPTION_LIST_TOOLS:
            display.show_info("Consultando tools disponibles en el servidor MCP...")
            try:
                tools = await list_mcp_tools()
                display.show_mcp_tools(tools)
            except MCPConnectionError as exc:
                display.show_connection_error(exc.server_url)

        again = await questionary.confirm(
            "¿Quieres realizar otra consulta?", default=True
        ).ask_async()
        if not again:
            display.show_goodbye()
            return

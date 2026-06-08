import questionary

from mcp_sitrep import display, gemini
from mcp_sitrep.client import MCPConnectionError, call_tool_via_mcp, list_mcp_tools


async def run_cli() -> None:
    display.show_startup_banner("mcp-sitrep-cli")
    display.show_info("Conectando al servidor MCP para descubrir herramientas disponibles...")

    try:
        mcp_tools = await list_mcp_tools()
    except MCPConnectionError as exc:
        display.show_connection_error(exc.server_url)
        return

    display.show_mcp_tools(mcp_tools)
    display.show_info(
        "Escribe tu consulta en lenguaje natural. "
        "El asistente elegirá y ejecutará las herramientas necesarias.\n"
        "Espacios disponibles: Playa del Arenal (PlayaArenal_1), "
        "Playa La Grava (PlayaGrava_2), Puerto Náutico (PuertoJavea_3).\n"
        "Escribe 'salir' para terminar.\n"
    )

    while True:
        question = await questionary.text("Consulta:").ask_async()

        if question is None:
            break
        question = question.strip()
        if question.lower() in ("salir", "exit", "quit", ""):
            break

        display.show_info("El asistente está procesando tu consulta...")
        try:
            response = await gemini.run_agent(
                user_query=question,
                mcp_tools=mcp_tools,
                tool_executor=call_tool_via_mcp,
                on_tool_call=display.show_tool_call,
            )
            display.show_natural_response("Asistente SitRep", response)
        except MCPConnectionError as exc:
            display.show_connection_error(exc.server_url)

        again = await questionary.confirm(
            "¿Tienes otra consulta?", default=True
        ).ask_async()
        if not again:
            break

    display.show_goodbye()

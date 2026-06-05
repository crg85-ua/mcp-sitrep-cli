import json
from collections.abc import Callable
from typing import Any

from google import genai
from google.genai import types

from mcp_sitrep.config import settings

_client: genai.Client | None = None

_SYSTEM_INSTRUCTION = (
    "Eres un asistente inteligente del sistema de monitorización SitRep para espacios naturales. "
    "Tienes herramientas para consultar datos meteorológicos, de aforo y de aparcamiento. "
    "Cuando el usuario haga una pregunta, decide qué herramientas necesitas y úsalas para obtener "
    "los datos. Responde siempre en español, de forma clara y concisa. "
    "Si necesitas el idEspacio y el usuario no lo ha indicado, pídelo antes de llamar a ninguna herramienta."
)

_MAX_TOOL_ROUNDS = 5

_TOOL_DESCRIPTIONS = {
    "GetWeatherAnalysisWithAI": "análisis meteorológico del espacio",
    "GetOccupancyAnalysisWithAI": "análisis de aforo y ocupación del espacio",
    "GetParkingAnalysisWithAI": "análisis de disponibilidad de aparcamiento",
}


def _get_client() -> genai.Client:
    global _client
    if _client is None:
        _client = genai.Client(api_key=settings.gemini.api_key)
    return _client


def _json_schema_to_gemini(schema: dict[str, Any]) -> types.Schema:
    _type_map: dict[str, types.Type] = {
        "string": types.Type.STRING,
        "integer": types.Type.INTEGER,
        "number": types.Type.NUMBER,
        "boolean": types.Type.BOOLEAN,
        "object": types.Type.OBJECT,
        "array": types.Type.ARRAY,
    }
    raw_type = schema.get("type", "object")
    if isinstance(raw_type, list):
        raw_type = next((t for t in raw_type if t != "null"), "string")
    gemini_type = _type_map.get(raw_type, types.Type.OBJECT)
    description = schema.get("description", "")

    if gemini_type == types.Type.OBJECT:
        props = schema.get("properties", {})
        required = schema.get("required") or []
        return types.Schema(
            type=gemini_type,
            description=description,
            properties={k: _json_schema_to_gemini(v) for k, v in props.items()},
            required=required if required else None,
        )
    if gemini_type == types.Type.ARRAY:
        return types.Schema(
            type=gemini_type,
            description=description,
            items=_json_schema_to_gemini(schema.get("items", {})),
        )
    return types.Schema(type=gemini_type, description=description)


def _build_gemini_tool(mcp_tools: list[dict[str, Any]]) -> types.Tool:
    declarations = []
    for tool in mcp_tools:
        input_schema = tool.get("input_schema") or {}
        declarations.append(
            types.FunctionDeclaration(
                name=tool["name"],
                description=tool.get("description", ""),
                parameters=_json_schema_to_gemini(input_schema),
            )
        )
    return types.Tool(function_declarations=declarations)


async def run_agent(
    user_query: str,
    mcp_tools: list[dict[str, Any]],
    tool_executor: Callable,
    on_tool_call: Callable | None = None,
) -> str:
    """
    Bucle agente: envía la pregunta a Gemini con las definiciones de tools,
    ejecuta las herramientas que el LLM elija (vía tool_executor) y devuelve
    la respuesta final en lenguaje natural.
    """
    client = _get_client()
    gemini_tool = _build_gemini_tool(mcp_tools)

    contents: list[types.Content] = [
        types.Content(role="user", parts=[types.Part(text=user_query)])
    ]

    response = None
    for _ in range(_MAX_TOOL_ROUNDS):
        response = await client.aio.models.generate_content(
            model=settings.gemini.model_name,
            contents=contents,
            config=types.GenerateContentConfig(
                tools=[gemini_tool],
                system_instruction=_SYSTEM_INSTRUCTION,
            ),
        )

        parts = response.candidates[0].content.parts or []
        function_calls = [p.function_call for p in parts if p.function_call is not None]

        if not function_calls:
            return response.text

        # Añadir respuesta del modelo (con las llamadas a herramientas) al historial
        contents.append(response.candidates[0].content)

        # Ejecutar cada herramienta y recoger resultados
        response_parts: list[types.Part] = []
        for fc in function_calls:
            args = dict(fc.args) if fc.args else {}
            if on_tool_call is not None:
                on_tool_call(fc.name, args)
            result = await tool_executor(fc.name, args)
            response_parts.append(
                types.Part(
                    function_response=types.FunctionResponse(
                        name=fc.name,
                        response={"output": result},
                    )
                )
            )

        contents.append(types.Content(role="user", parts=response_parts))

    # Si se agotaron los rounds, devolver el último texto disponible
    try:
        return response.text
    except Exception:
        return "No se pudo obtener una respuesta del asistente."


async def interpret_response(tool_name: str, data: dict[str, Any]) -> str:
    client = _get_client()
    tool_desc = _TOOL_DESCRIPTIONS.get(tool_name, tool_name)

    prompt = (
        f"Eres un asistente del sistema de monitorización.\n\n"
        f"Se ha ejecutado un {tool_desc} y el servidor ha devuelto los siguientes datos:\n\n"
        f"{json.dumps(data, indent=2, ensure_ascii=False)}\n\n"
        f"Proporciona una respuesta en español en lenguaje natural que:\n"
        f"- Resuma el estado actual de forma clara y amigable\n"
        f"- Destaque los aspectos más relevantes\n"
        f"- Mencione alertas o recomendaciones importantes si las hay\n\n"
        f"Responde en texto plano, de forma concisa (máximo 6 líneas). Sin maYrkdown."
    )

    response = await client.aio.models.generate_content(
        model=settings.gemini.model_name,
        contents=prompt,
    )
    return response.text

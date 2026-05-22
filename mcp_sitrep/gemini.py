import json
from typing import Any

from google import genai

from mcp_sitrep.config import settings

_client: genai.Client | None = None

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

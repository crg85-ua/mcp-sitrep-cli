from dataclasses import dataclass
from pathlib import Path

import yaml


@dataclass(frozen=True)
class MCPConfig:
    server_url: str
    mcp_endpoint: str
    parking_tool: str
    weather_tool: str
    occupancy_tool: str
    timeout: int


@dataclass(frozen=True)
class GeminiConfig:
    api_key: str
    model_name: str


@dataclass(frozen=True)
class Settings:
    mcp: MCPConfig
    gemini: GeminiConfig


def _load_settings() -> Settings:
    config_path = Path(__file__).resolve().parent.parent / "config.yaml"
    with config_path.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f)

    return Settings(
        mcp=MCPConfig(
            server_url=data["mcp"]["server_url"],
            mcp_endpoint=data["mcp"]["mcp_endpoint"],
            parking_tool=data["mcp"]["parking_tool"],
            weather_tool=data["mcp"]["weather_tool"],
            occupancy_tool=data["mcp"]["occupancy_tool"],
            timeout=int(data["mcp"]["timeout"]),
        ),
        gemini=GeminiConfig(
            api_key=data["gemini"]["api_key"],
            model_name=data["gemini"].get("model_name", "models/gemini-2.5-flash"),
        ),
    )


settings: Settings = _load_settings()

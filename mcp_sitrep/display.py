import json
from typing import Any

from rich.console import Console
from rich.panel import Panel
from rich.syntax import Syntax

from mcp_sitrep.config import settings

console = Console()


def show_startup_banner(project_name: str) -> None:
    banner = (
        f"[bold cyan]{project_name}[/bold cyan]\n"
        f"Servidor MCP: [yellow]{settings.mcp.server_url}[/yellow]"
    )
    console.print(Panel(banner, title="MCPSitRep CLI", border_style="cyan"))


def show_result(tool_name: str, payload: dict[str, Any]) -> None:
    pretty_json = json.dumps(payload, indent=2, ensure_ascii=False)
    syntax = Syntax(pretty_json, "json", theme="monokai", line_numbers=False, word_wrap=True)
    console.print(
        Panel(
            syntax,
            title=f"[bold green]Resultado: {tool_name}[/bold green]",
            border_style="green",
        )
    )


def show_error(message: str) -> None:
    console.print(Panel(f"[bold red]{message}[/bold red]", title="Error", border_style="red"))


def show_connection_error(server_url: str) -> None:
    message = (
        f"[bold red]No se pudo conectar al servidor MCP[/bold red]\n\n"
        f"URL intentada: [yellow]{server_url}[/yellow]\n\n"
        f"Verifica que el servidor MCPSitRep esté corriendo y accesible."
    )
    console.print(Panel(message, title="Error de conexión", border_style="red"))


def show_required_field_error(field_name: str) -> None:
    message = (
        f"[bold red]El campo '{field_name}' es obligatorio.[/bold red]\n\n"
        f"Sin un {field_name} no se puede llamar al servidor MCPSitRep."
    )
    console.print(Panel(message, title="Parámetro requerido", border_style="red"))


def show_natural_response(tool_name: str, text: str) -> None:
    console.print(
        Panel(
            f"[white]{text}[/white]",
            title=f"[bold magenta]Interpretacion IA: {tool_name}[/bold magenta]",
            border_style="magenta",
        )
    )


def show_goodbye() -> None:
    console.print(Panel("[bold cyan]¡Hasta luego![/bold cyan]", border_style="cyan"))


def show_info(message: str) -> None:
    console.print(f"[cyan]{message}[/cyan]")


def show_tool_call(tool_name: str, args: dict[str, Any]) -> None:
    args_str = ", ".join(f"{k}={v!r}" for k, v in args.items())
    console.print(f"[dim]  → [bold]{tool_name}[/bold]({args_str})[/dim]")


def show_mcp_tools(tools: list[Any]) -> None:
    if not tools:
        console.print(Panel("[yellow]El servidor no expone ningún tool vía MCP.[/yellow]", title="Tools MCP", border_style="yellow"))
        return
    lines = "\n".join(
        f"[bold cyan]{t['name']}[/bold cyan]  [dim]{t['description']}[/dim]"
        for t in tools
    )
    console.print(Panel(lines, title="[bold]Tools registrados en el servidor MCP[/bold]", border_style="cyan"))


def show_mcp_handshake(init_result: Any) -> None:
    server_info = getattr(init_result, "serverInfo", None)
    name = getattr(server_info, "name", "desconocido") if server_info else "desconocido"
    version = getattr(server_info, "version", "?") if server_info else "?"
    protocol = getattr(init_result, "protocolVersion", "?")
    message = (
        f"[bold green]Handshake MCP completado[/bold green]\n"
        f"Servidor : [yellow]{name} v{version}[/yellow]\n"
        f"Protocolo: [yellow]{protocol}[/yellow]"
    )
    console.print(Panel(message, title="Conexión MCP", border_style="green"))

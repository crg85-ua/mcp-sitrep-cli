import asyncio

from mcp_sitrep.cli import run_cli


def main() -> None:
    try:
        asyncio.run(run_cli())
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()

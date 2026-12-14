from __future__ import annotations

import asyncio
import typer

from broadcast_server.client import run_client
from broadcast_server.server import run_server

app = typer.Typer(help="Broadcast Server CLI")


@app.command()
def start(
    host: str = typer.Option("0.0.0.0", "--host", "-h", help="Bind host"),
    port: int = typer.Option(8080, "--port", "-p", help="Bind port"),
) -> None:
    """Start the FastAPI broadcast server."""
    asyncio.run(run_server(host=host, port=port))


@app.command()
def connect(
    url: str = typer.Option("ws://127.0.0.1:8080", "--url", "-u", help="Server URL"),
    username: str = typer.Option("cli-user", "--username", "-n", help="Display username"),
) -> None:
    """Connect to a running broadcast server as a CLI client."""
    asyncio.run(run_client(url=url, username=username))
from __future__ import annotations

import asyncio
import json
import signal
from pathlib import Path
from typing import Any

import uvicorn
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

STATIC_DIR = Path(__file__).resolve().parent / "static"


class ConnectionManager:
    def __init__(self) -> None:
        self._connections: set[WebSocket] = set()
        self._usernames: dict[WebSocket, str] = {}
        self._lock = asyncio.Lock()

    async def connect(self, websocket: WebSocket, username: str) -> None:
        await websocket.accept()
        async with self._lock:
            self._connections.add(websocket)
            self._usernames[websocket] = username

    async def disconnect(self, websocket: WebSocket) -> str | None:
        async with self._lock:
            self._connections.discard(websocket)
            return self._usernames.pop(websocket, None)

    async def broadcast(self, payload: dict[str, Any]) -> None:
        message = json.dumps(payload)
        async with self._lock:
            targets = list(self._connections)

        stale: list[WebSocket] = []
        for ws in targets:
            try:
                await ws.send_text(message)
            except Exception:
                stale.append(ws)

        if stale:
            async with self._lock:
                for ws in stale:
                    self._connections.discard(ws)
                    self._usernames.pop(ws, None)


def create_app(manager: ConnectionManager) -> FastAPI:
    app = FastAPI(title="Broadcast Server")

    if STATIC_DIR.is_dir():
        app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

    @app.get("/")
    async def index() -> FileResponse:
        return FileResponse(STATIC_DIR / "index.html")

    @app.get("/healthz")
    async def healthz() -> dict[str, str]:
        return {"status": "ok"}

    @app.websocket("/ws")
    async def websocket_endpoint(websocket: WebSocket) -> None:
        username = websocket.query_params.get("username", "").strip() or f"guest-{id(websocket) % 1000}"
        await manager.connect(websocket, username)
        await manager.broadcast({"type": "system", "text": f"{username} joined the broadcast room."})

        try:
            while True:
                raw = await websocket.receive_text()
                try:
                    data = json.loads(raw)
                    text = str(data.get("text", "")).strip()
                except json.JSONDecodeError:
                    text = raw.strip()

                if not text:
                    continue

                await manager.broadcast({
                    "type": "chat",
                    "sender": username,
                    "text": text,
                })
        except WebSocketDisconnect:
            pass
        finally:
            left_user = await manager.disconnect(websocket)
            if left_user:
                await manager.broadcast({
                    "type": "system",
                    "text": f"{left_user} left the broadcast room.",
                })

    return app


async def run_server(host: str = "0.0.0.0", port: int = 8080) -> None:
    manager = ConnectionManager()
    app = create_app(manager)

    config = uvicorn.Config(app, host=host, port=port, log_level="info")
    server = uvicorn.Server(config)

    loop = asyncio.get_running_loop()
    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            loop.add_signal_handler(sig, lambda: setattr(server, "should_exit", True))
        except NotImplementedError:
            pass

    try:
        await server.serve()
    finally:
        for ws in list(manager._connections):
            try:
                await ws.close(code=1001, reason="Server shutting down")
            except Exception:
                pass
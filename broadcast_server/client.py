from __future__ import annotations

import asyncio
import json
from urllib.parse import quote

import websockets


def _build_ws_url(url: str, username: str) -> str:
    cleaned = url.strip().rstrip("/")
    if cleaned.startswith("http://"):
        cleaned = "ws://" + cleaned[len("http://") :]
    elif cleaned.startswith("https://"):
        cleaned = "wss://" + cleaned[len("https://") :]
    elif not cleaned.startswith(("ws://", "wss://")):
        cleaned = "ws://" + cleaned

    if not cleaned.endswith("/ws"):
        cleaned = f"{cleaned}/ws"

    return f"{cleaned}?username={quote(username)}"


async def _receive_messages(ws: websockets.ClientConnection) -> None:
    try:
        async for raw in ws:
            try:
                msg = json.loads(str(raw))
            except json.JSONDecodeError:
                print(str(raw))
                continue

            msg_type = msg.get("type")
            if msg_type == "system":
                print(f"* {msg.get('text', '')}")
            elif msg_type == "chat":
                print(f"{msg.get('sender', 'user')}: {msg.get('text', '')}")
    except websockets.ConnectionClosed:
        print("\n[Disconnected from server]")


async def _send_messages(ws: websockets.ClientConnection) -> None:
    while True:
        try:
            line = await asyncio.to_thread(input, "> ")
        except (EOFError, KeyboardInterrupt):
            break

        text = line.strip()
        if not text:
            continue
        if text in ("/exit", "/quit"):
            break

        await ws.send(json.dumps({"text": text}))


async def run_client(url: str = "ws://127.0.0.1:8080", username: str = "cli-user") -> None:
    ws_url = _build_ws_url(url, username)
    print(f"Connecting to {ws_url} as '{username}'... (type /exit to quit)")

    try:
        async with websockets.connect(ws_url) as ws:
            recv_task = asyncio.create_task(_receive_messages(ws))
            send_task = asyncio.create_task(_send_messages(ws))

            _, pending = await asyncio.wait(
                {recv_task, send_task},
                return_when=asyncio.FIRST_COMPLETED,
            )
            for task in pending:
                task.cancel()
            await asyncio.gather(*pending, return_exceptions=True)
    except OSError as exc:
        print(f"Connection error: {exc}")
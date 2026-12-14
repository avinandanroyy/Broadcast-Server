# Real-Time Broadcast Server

A lightweight, real-time WebSocket broadcast server and multi-client chat application built with **Python**, **FastAPI**, **Typer**, and **Vanilla HTML/CSS/JavaScript**.

Clients can connect either from a browser or directly from the terminal using the `broadcast-server` CLI, send messages, and broadcast them in real time to every connected participant on localhost or across a local network (LAN).

---

## Features

- **Single-Port Architecture:** Serves both the browser UI (`/`) and real-time WebSocket endpoint (`/ws`) from one FastAPI server.
- **CLI & Web Clients:** Connect via terminal (`broadcast-server connect`) or browser (`http://<host>:<port>`).
- **Graceful Connection Lifecycle:** Tracks active connections safely, broadcasts join/leave notifications, removes disconnected clients automatically, and handles clean server shutdown (`Ctrl + C`).
- **LAN Ready:** Bind to `0.0.0.0` so phones, tablets, and other laptops on the same Wi-Fi network can join.

---

## Project Structure

```text
broadcast-server/
├── pyproject.toml
├── README.md
└── broadcast_server/
    ├── __init__.py
    ├── cli.py          # Typer CLI commands (start / connect)
    ├── server.py       # FastAPI app, WebSocket endpoint, ConnectionManager
    ├── client.py       # Async terminal WebSocket client
    └── static/
        ├── index.html  # Web chat interface
        ├── styles.css  # UI layout and styling
        └── app.js      # Browser WebSocket logic
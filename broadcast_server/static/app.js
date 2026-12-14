const statusEl = document.getElementById("status");
const usernameInput = document.getElementById("username");
const reconnectBtn = document.getElementById("reconnect-btn");
const messagesEl = document.getElementById("messages");
const chatForm = document.getElementById("chat-form");
const messageInput = document.getElementById("message-input");

let socket = null;

function appendSystem(text) {
  const div = document.createElement("div");
  div.className = "msg system";
  div.textContent = text;
  messagesEl.appendChild(div);
  messagesEl.scrollTop = messagesEl.scrollHeight;
}

function appendChat(sender, text) {
  const div = document.createElement("div");
  div.className = "msg";

  const senderSpan = document.createElement("span");
  senderSpan.className = "sender";
  senderSpan.textContent = `${sender}:`;

  div.appendChild(senderSpan);
  div.appendChild(document.createTextNode(text));
  messagesEl.appendChild(div);
  messagesEl.scrollTop = messagesEl.scrollHeight;
}

function connectSocket() {
  if (socket && (socket.readyState === WebSocket.OPEN || socket.readyState === WebSocket.CONNECTING)) {
    socket.close();
  }

  const name = usernameInput.value.trim() || "web-user";
  const protocol = location.protocol === "https:" ? "wss://" : "ws://";
  const wsUrl = `${protocol}${location.host}/ws?username=${encodeURIComponent(name)}`;

  statusEl.textContent = "Connecting...";
  statusEl.className = "status";

  const ws = new WebSocket(wsUrl);
  socket = ws;

  ws.onopen = () => {
    if (ws !== socket) return;
    statusEl.textContent = `Connected as ${name}`;
    statusEl.className = "status connected";
  };

  ws.onmessage = (event) => {
    if (ws !== socket) return;
    const payload = JSON.parse(event.data);
    if (payload.type === "system") {
      appendSystem(payload.text);
    } else if (payload.type === "chat") {
      appendChat(payload.sender, payload.text);
    }
  };

  ws.onclose = () => {
    if (ws !== socket) return;
    statusEl.textContent = "Disconnected";
    statusEl.className = "status disconnected";
  };

  ws.onerror = () => {
    if (ws !== socket) return;
    appendSystem("WebSocket error occurred.");
  };
}

reconnectBtn.addEventListener("click", connectSocket);

chatForm.addEventListener("submit", (event) => {
  event.preventDefault();
  const text = messageInput.value.trim();
  if (!text) return;

  if (!socket || socket.readyState !== WebSocket.OPEN) {
    appendSystem("Not connected. Click Join to connect.");
    return;
  }

  socket.send(JSON.stringify({ text }));
  messageInput.value = "";
  messageInput.focus();
});

connectSocket();
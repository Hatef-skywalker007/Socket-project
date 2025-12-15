# Socket-project

Simple WebSocket test project

Files:
- `server.py` — simple echo WebSocket server (Python, websockets)
- `Client_Network.py` — Tkinter GUI WebSocket client with reconnection and message queue
- `test_connect.py` — small script to exercise the server

Quick start (Windows PowerShell):

```powershell
py -m pip install -r requirements.txt
py server.py
# In another terminal run the client GUI:
py Client_Network.py
```

Notes:
- The server listens on `ws://127.0.0.1:8000` by default.
- The client will queue messages while disconnected and try to reconnect with exponential backoff.

TLS (wss) usage:

1. Create a certificate and key (example with OpenSSL):

```powershell
openssl req -x509 -newkey rsa:4096 -days 365 -nodes -keyout key.pem -out cert.pem -subj "/CN=localhost"
```

2. Run the server with TLS:

```powershell
py server.py --certfile cert.pem --keyfile key.pem
```

3. Connect the client to `wss://localhost:8000`.

Client settings:
- Auto-Reconnect: toggle automatic reconnect attempts.
- Max Attempts: 0 means unlimited; otherwise client stops after that many reconnect attempts.
- Clear Queue: clears any queued messages waiting for connection.


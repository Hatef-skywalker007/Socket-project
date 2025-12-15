# Demo Steps (short script)

1) Install dependencies

```powershell
py -m pip install -r requirements.txt
```

2) TLS quick test (auto-generates certs and runs an automated connect)

```powershell
py tls_test.py
# expect: "recv: Echo: hello over tls"
```

3) WS echo test

Open terminal A:
```powershell
py server.py
```

Open terminal B:
```powershell
py test_connect.py
# expect: "Received: Echo: hello" and "Received: {\"type\": \"_pong\"}"
```

4) GUI reconnect demo

- Start `Client_Network.py` and leave server off
- Send a message, it will be queued (check "Queued: N")
- Start `py server.py` and watch queued messages flush and appear in GUI
- Stop the server (Ctrl+C) — watch reconnect messages in GUI or open the Log window

5) Notes for presenter
- Use `Max Attempts` to demonstrate stopping after N tries
- Use `Show Logs` to pop the log window and switch filter to `ERROR` if you want to focus on failures

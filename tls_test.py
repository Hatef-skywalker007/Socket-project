import ssl
import threading
import time
import os
from generate_cert import generate_self_signed_cert

# create certs
cert, key = generate_self_signed_cert('cert.pem', 'key.pem')

print('Starting server (wss) with generated cert...')
import server

def run_server():
    server.main_args = {'host':'127.0.0.1','port':8003,'certfile':cert,'keyfile':key}
    # call run_server coroutine directly
    import asyncio
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.load_cert_chain(certfile=cert, keyfile=key)
    async def _run():
        await server.run_server('127.0.0.1', 8003, ssl_context=ctx)
    try:
        asyncio.run(_run())
    except KeyboardInterrupt:
        pass

thr = threading.Thread(target=run_server, daemon=True)
thr.start()

time.sleep(0.5)

print('Connecting client (wss) with verification disabled')
import websocket
try:
    ws = websocket.create_connection('wss://127.0.0.1:8003', sslopt={"cert_reqs": ssl.CERT_NONE})
    ws.send('hello over tls')
    print('recv:', ws.recv())
    ws.close()
except Exception as e:
    print('TLS test failed:', e)

print('Done, cleaning up cert files')
try:
    os.remove(cert)
    os.remove(key)
except Exception:
    pass

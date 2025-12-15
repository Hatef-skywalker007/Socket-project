"""Simple WebSocket echo server for local testing.

Run:
	python server.py

This server echoes received messages and responds to a small JSON _ping/_pong
handshake so the GUI client can use a periodic heartbeat message.
"""
import argparse
import asyncio
import json
import logging
import ssl
from websockets import serve, exceptions

logging.basicConfig(level=logging.INFO, format="[%(asctime)s] %(message)s")


async def handler(ws, path=None):
	addr = getattr(ws, 'remote_address', None)
	logging.info(f"Client connected: {addr}")
	try:
		async for msg in ws:
			logging.info(f"Recv from {addr}: {msg}")
			# simple JSON ping/pong support
			try:
				data = json.loads(msg)
				if isinstance(data, dict) and data.get("type") == "_ping":
					await ws.send(json.dumps({"type": "_pong"}))
					continue
			except Exception:
				pass

			# echo back
			await ws.send(f"Echo: {msg}")
	except exceptions.ConnectionClosedOK:
		logging.info(f"Client disconnected normally: {addr}")
	except exceptions.ConnectionClosedError as e:
		logging.info(f"Client disconnected with error {e}: {addr}")
	finally:
		logging.info(f"Connection closed: {addr}")


async def run_server(host, port, ssl_context=None):
	logging.info(f"Starting WebSocket server on {('wss' if ssl_context else 'ws')}://{host}:{port}")
	async with serve(handler, host, port, ssl=ssl_context):
		await asyncio.Future()  # run forever


def create_ssl_context(certfile, keyfile):
	ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
	ctx.load_cert_chain(certfile=certfile, keyfile=keyfile)
	return ctx


def main():
	parser = argparse.ArgumentParser(description='Simple WebSocket echo server')
	parser.add_argument('--host', default='127.0.0.1')
	parser.add_argument('--port', type=int, default=8000)
	parser.add_argument('--certfile', help='PEM certificate file to enable TLS (wss)')
	parser.add_argument('--keyfile', help='PEM private key file for TLS')
	args = parser.parse_args()

	ssl_ctx = None
	if args.certfile and args.keyfile:
		ssl_ctx = create_ssl_context(args.certfile, args.keyfile)

	try:
		asyncio.run(run_server(args.host, args.port, ssl_context=ssl_ctx))
	except KeyboardInterrupt:
		logging.info('Server stopped by user')


if __name__ == '__main__':
	main()


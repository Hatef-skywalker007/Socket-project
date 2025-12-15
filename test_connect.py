import time
import websocket

URL = "ws://localhost:8000"

def simple_test():
    try:
        ws = websocket.create_connection(URL, timeout=5)
        print("Connected")
        ws.send("hello server")
        resp = ws.recv()
        print("Received:", resp)
        # send json ping to test ping/pong handling
        ws.send('{"type":"_ping"}')
        resp = ws.recv()
        print("Received:", resp)
        ws.close()
    except Exception as e:
        print("Test failed:", e)

if __name__ == '__main__':
    simple_test()

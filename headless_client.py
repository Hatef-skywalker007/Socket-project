import threading
import time
import websocket

class HeadlessClient:
    def __init__(self, url, sslopt=None, max_attempts=0):
        self.url = url
        self.ws = None
        self.is_connected = False
        self._stop_reconnect = False
        self._send_queue = []
        self.sslopt = sslopt
        self.max_attempts = max_attempts

    def start(self):
        threading.Thread(target=self._connect_ws, daemon=True).start()

    def _connect_ws(self):
        attempts = 0
        base_delay = 1
        while not self._stop_reconnect:
            try:
                self.ws = websocket.WebSocketApp(
                    self.url,
                    on_open=self.on_open,
                    on_message=self.on_message,
                    on_error=self.on_error,
                    on_close=self.on_close,
                )
                self.ws.run_forever(ping_interval=10, ping_timeout=5, sslopt=self.sslopt)
            except Exception as e:
                print("Connection Error:", e)

            attempts += 1
            if self.max_attempts and attempts >= self.max_attempts:
                print('Max reconnect attempts reached; giving up')
                break
            delay = min(10, base_delay * (2 ** (attempts - 1)))
            print(f"Reconnecting in {delay}s")
            time.sleep(delay)

    def on_open(self, ws):
        self.is_connected = True
        print("Connected")
        while self._send_queue:
            m = self._send_queue.pop(0)
            ws.send(m)
            print("Flushed queued:", m)

    def on_message(self, ws, msg):
        print("Got:", msg)

    def on_error(self, ws, err):
        print("Err:", err)

    def on_close(self, ws, *args):
        self.is_connected = False
        print("Closed")

    def send(self, msg):
        if self.is_connected and self.ws:
            self.ws.send(msg)
        else:
            self._send_queue.append(msg)


if __name__ == '__main__':
    c = HeadlessClient('ws://127.0.0.1:8000')
    c.start()
    # try sending while disconnected
    c.send('hello queued')
    time.sleep(1)
    c.send('another queued')
    time.sleep(5)
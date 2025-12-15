import tkinter as tk
from tkinter import scrolledtext, messagebox
import websocket
import threading
import json
from datetime import datetime

class WebSocketClient:
    def __init__(self, root):
        self.root = root
        self.root.title("WebSocket Client")
        self.root.geometry("600x500")
        self.root.configure(bg="#f0f0f0")
        
        self.ws = None
        self.is_connected = False
        self._stop_reconnect = False
        self._send_queue = []
        self._log_window = None
        
        # Header
        header = tk.Label(root, text="WebSocket Client", font=("Arial", 16, "bold"), bg="#2c3e50", fg="white", pady=10)
        header.pack(fill=tk.X)
        
        # Connection Frame
        conn_frame = tk.Frame(root, bg="#f0f0f0")
        conn_frame.pack(fill=tk.X, padx=10, pady=10)
        
        tk.Label(conn_frame, text="Server URL:", bg="#f0f0f0").pack(side=tk.LEFT)
        self.url_entry = tk.Entry(conn_frame, width=30)
        self.url_entry.insert(0, "ws://localhost:8000")
        self.url_entry.pack(side=tk.LEFT, padx=5)
        
        self.connect_btn = tk.Button(conn_frame, text="Connect", command=self.connect, bg="#27ae60", fg="white", padx=10)
        self.connect_btn.pack(side=tk.LEFT, padx=5)
        
        self.disconnect_btn = tk.Button(conn_frame, text="Disconnect", command=self.disconnect, bg="#e74c3c", fg="white", padx=10, state=tk.DISABLED)
        self.disconnect_btn.pack(side=tk.LEFT, padx=5)
        
        # Reconnect options
        opts_frame = tk.Frame(root, bg="#f0f0f0")
        opts_frame.pack(fill=tk.X, padx=10)

        self.auto_var = tk.BooleanVar(value=True)
        self.auto_cb = tk.Checkbutton(opts_frame, text="Auto-Reconnect", variable=self.auto_var, bg="#f0f0f0")
        self.auto_cb.pack(side=tk.LEFT)

        tk.Label(opts_frame, text="Max Attempts:", bg="#f0f0f0").pack(side=tk.LEFT, padx=(10,0))
        self.max_attempts_var = tk.IntVar(value=0)  # 0 means unlimited
        self.max_attempts_spin = tk.Spinbox(opts_frame, from_=0, to=1000, width=6, textvariable=self.max_attempts_var)
        self.max_attempts_spin.pack(side=tk.LEFT, padx=(0,10))

        self.queue_label = tk.Label(opts_frame, text="Queued: 0", bg="#f0f0f0")
        self.queue_label.pack(side=tk.RIGHT)

        self.clear_queue_btn = tk.Button(opts_frame, text="Clear Queue", command=self.clear_queue)
        self.clear_queue_btn.pack(side=tk.RIGHT, padx=(0,10))
        
        # Log window controls
        tk.Label(opts_frame, text="Logs:", bg="#f0f0f0").pack(side=tk.LEFT, padx=(10,0))
        self.log_level_var = tk.StringVar(value='ALL')
        self.log_level_menu = tk.OptionMenu(opts_frame, self.log_level_var, 'ALL', 'ERROR', 'NONE')
        self.log_level_menu.config(width=6)
        self.log_level_menu.pack(side=tk.LEFT)

        self.show_logs_var = tk.BooleanVar(value=False)
        self.show_logs_cb = tk.Checkbutton(opts_frame, text="Show Logs", variable=self.show_logs_var, bg="#f0f0f0", command=self.toggle_log_window)
        self.show_logs_cb.pack(side=tk.LEFT, padx=(5,0))
        
        # Messages Display
        tk.Label(root, text="Messages:", bg="#f0f0f0", font=("Arial", 10, "bold")).pack(anchor=tk.W, padx=10, pady=(10, 0))
        
        self.messages_display = scrolledtext.ScrolledText(root, height=12, width=70, state=tk.DISABLED, bg="white")
        self.messages_display.pack(padx=10, pady=5, fill=tk.BOTH, expand=True)
        
        # Message Input Frame
        input_frame = tk.Frame(root, bg="#f0f0f0")
        input_frame.pack(fill=tk.X, padx=10, pady=10)
        
        tk.Label(input_frame, text="Message:", bg="#f0f0f0").pack(anchor=tk.W)
        self.message_entry = tk.Entry(input_frame, width=70)
        self.message_entry.pack(fill=tk.X, pady=5)
        self.message_entry.bind("<Return>", lambda e: self.send_message())
        
        # Send Button
        self.send_btn = tk.Button(input_frame, text="Send", command=self.send_message, bg="#3498db", fg="white", padx=20, state=tk.DISABLED)
        self.send_btn.pack(pady=5)
        
        # Status Bar
        self.status_label = tk.Label(root, text="Status: Disconnected", bg="#ecf0f1", fg="#e74c3c", pady=5)
        self.status_label.pack(fill=tk.X)
    
    def connect(self):
        url = self.url_entry.get()
        if not url:
            messagebox.showerror("Error", "Please enter server URL")
            return
        self._stop_reconnect = False
        threading.Thread(target=self._connect_ws, args=(url,), daemon=True).start()
    
    def _connect_ws(self, url):
        import time

        self._reconnect_attempts = 0
        attempts = 0
        base_delay = 1
        while not self._stop_reconnect and self.auto_var.get():
            try:
                self.ws = websocket.WebSocketApp(
                    url,
                    on_open=self.on_open,
                    on_message=self.on_message,
                    on_error=self.on_error,
                    on_close=self.on_close
                )
                # run_forever will block until connection closes; ping_interval keeps the socket alive
                self.ws.run_forever(ping_interval=20, ping_timeout=10)
            except Exception as e:
                self.log_message(f"Connection Error: {str(e)}", "error")

            if self._stop_reconnect or not self.auto_var.get():
                break

            # increment and check max attempts
            attempts += 1
            self._reconnect_attempts = attempts
            max_attempts = int(self.max_attempts_var.get() or 0)
            if max_attempts > 0 and attempts >= max_attempts:
                self.log_message("Max reconnect attempts reached; giving up.", "system")
                break

            # Reconnect with exponential backoff
            delay = min(30, base_delay * (2 ** (attempts - 1)))
            self.log_message(f"Reconnecting in {delay} seconds...", "system")
            time.sleep(delay)

        self.log_message("Reconnection loop ended", "system")
    
    def on_open(self, ws):
        self.is_connected = True
        self.root.after(0, lambda: self.update_ui_connected(True))
        self.log_message("Connected to server", "system")
        # flush queued messages
        try:
            while self._send_queue:
                msg = self._send_queue.pop(0)
                ws.send(msg)
                self.log_message(f"(Queued) You: {msg}", "sent")
        except Exception as e:
            self.log_message(f"Send queued message error: {e}", "error")
        self.update_queue_label()
    
    def on_message(self, ws, message):
        self.log_message(f"Server: {message}", "received")
    
    def on_error(self, ws, error):
        self.log_message(f"Error: {str(error)}", "error")
    
    def on_close(self, ws, close_status_code, close_msg):
        self.is_connected = False
        self.root.after(0, lambda: self.update_ui_connected(False))
        self.log_message("Disconnected from server", "system")
    
    def send_message(self):
        message = self.message_entry.get()
        if not message:
            return

        if not self.is_connected:
            # queue the message and attempt to connect
            self._send_queue.append(message)
            messagebox.showinfo("Info", "Message queued until connection is established")
            # trigger connect if not already trying
            if not self.ws:
                threading.Thread(target=self._connect_ws, args=(self.url_entry.get(),), daemon=True).start()
            return

        try:
            self.ws.send(message)
            self.log_message(f"You: {message}", "sent")
            self.message_entry.delete(0, tk.END)
        except Exception as e:
            self.log_message(f"Send Error: {str(e)}", "error")
            # queue on failure
            self._send_queue.append(message)
            self.update_queue_label()
    
    def disconnect(self):
        # stop reconnect loop and close active socket
        self._stop_reconnect = True
        if self.ws:
            try:
                self.ws.close()
            except Exception:
                pass
        self.update_queue_label()

    def clear_queue(self):
        self._send_queue.clear()
        self.update_queue_label()

    def update_queue_label(self):
        self.queue_label.config(text=f"Queued: {len(self._send_queue)}")
    
    def log_message(self, message, msg_type="info"):
        self.messages_display.config(state=tk.NORMAL)
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.messages_display.insert(tk.END, f"[{timestamp}] {message}\n")
        self.messages_display.see(tk.END)
        self.messages_display.config(state=tk.DISABLED)
        # also write to log window if visible and level matches
        if self._log_window:
            level = self.log_level_var.get()
            send = False
            if level == 'ALL':
                send = True
            elif level == 'ERROR' and msg_type == 'error':
                send = True
            elif level == 'NONE':
                send = False

            if send:
                try:
                    self._log_window.config(state=tk.NORMAL)
                    self._log_window.insert(tk.END, f"[{timestamp}] [{msg_type}] {message}\n")
                    self._log_window.see(tk.END)
                    self._log_window.config(state=tk.DISABLED)
                except Exception:
                    pass

    def toggle_log_window(self):
        show = self.show_logs_var.get()
        if show and not self._log_window:
            top = tk.Toplevel(self.root)
            top.title('Logs')
            txt = scrolledtext.ScrolledText(top, state=tk.DISABLED, height=15, width=80, bg='black', fg='white')
            txt.pack(fill=tk.BOTH, expand=True)
            self._log_window = txt
        elif not show and self._log_window:
            try:
                self._log_window.master.destroy()
            except Exception:
                pass
            self._log_window = None
    
    def update_ui_connected(self, connected):
        if connected:
            self.connect_btn.config(state=tk.DISABLED)
            self.disconnect_btn.config(state=tk.NORMAL)
            self.send_btn.config(state=tk.NORMAL)
            self.message_entry.config(state=tk.NORMAL)
            self.status_label.config(text="Status: Connected", fg="#27ae60")
        else:
            self.connect_btn.config(state=tk.NORMAL)
            self.disconnect_btn.config(state=tk.DISABLED)
            self.send_btn.config(state=tk.DISABLED)
            self.message_entry.config(state=tk.DISABLED)
            self.status_label.config(text="Status: Disconnected", fg="#e74c3c")

if __name__ == "__main__":
    try:
        print('Starting Client_Network GUI...')
        root = tk.Tk()
        app = WebSocketClient(root)
        print('GUI initialized, entering mainloop')
        root.mainloop()
    except Exception as e:
        print('Failed to start GUI:', e)
        try:
            with open('client_error.log', 'a', encoding='utf-8') as f:
                f.write(f"GUI start error: {e}\n")
        except Exception:
            pass
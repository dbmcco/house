import socket
import os
import threading
import json
import datetime
import uuid

SOCKET_PATH = "/tmp/house_eventbus.sock"

class HouseEventBus:
    def __init__(self):
        self.clients = []
        self.lock = threading.Lock()
        if os.path.exists(SOCKET_PATH):
            os.remove(SOCKET_PATH)

    def start(self):
        self.server_thread = threading.Thread(target=self._run_server, daemon=True)
        self.server_thread.start()
        print(f"[*] House EventBus started on {SOCKET_PATH}")

    def _run_server(self):
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as server:
            server.bind(SOCKET_PATH)
            server.listen()
            while True:
                conn, addr = server.accept()
                threading.Thread(target=self._handle_client, args=(conn,), daemon=True).start()

    def _handle_client(self, conn):
        with conn:
            while True:
                try:
                    data = conn.recv(4096)
                    if not data:
                        break
                    
                    event_str = data.decode('utf-8')
                    event = json.loads(event_str)
                    print(f"[EVENT] {event['type']} from {event['origin']}")
                    
                    self._broadcast(event_str)
                except Exception as e:
                    print(f"[ERROR] Bus Error: {e}")
                    break

    def _broadcast(self, message):
        with self.lock:
            for client in self.clients:
                try:
                    client.sendall(message.encode('utf-8'))
                except:
                    self.clients.remove(client)

    def add_client(self, conn):
        with self.lock:
            self.clients.append(conn)

if __name__ == "__main__":
    bus = HouseEventBus()
    bus.start()
    # Keep main thread alive
    import time
    while True:
        time.sleep(1)

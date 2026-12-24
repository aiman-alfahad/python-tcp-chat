"""Threaded TCP chat for trusted local networks."""
import argparse
import socketserver
import threading

MENU = "1) Active users | 2) Group chat | 3) Exit"
MAX_LINE = 4096


class ChatServer(socketserver.ThreadingTCPServer):
    daemon_threads = True
    allow_reuse_address = True

    def __init__(self, address):
        super().__init__(address, Session)
        self.users = {}
        self.lock = threading.Lock()

    def broadcast(self, message):
        with self.lock:
            recipients = list(self.users.values())
        for recipient in recipients:
            try:
                recipient.send(message)
            except OSError:
                continue


class Session(socketserver.StreamRequestHandler):
    def send(self, message):
        with self.write_lock:
            self.request.sendall((message + "\n").encode())

    def read(self):
        data = self.rfile.readline(MAX_LINE + 1)
        if not data or len(data) > MAX_LINE or not data.endswith(b"\n"):
            raise ConnectionError
        return data.decode().strip()

    def prompt(self, label):
        while True:
            self.send("? " + label)
            value = self.read()
            if value.isprintable() and len(value) <= 32:
                return value
            self.send("Enter 1–32 printable characters.")

    def handle(self):
        self.write_lock = threading.Lock()
        server = self.server
        user_id = None
        try:
            self.request.settimeout(60)
            self.name = self.prompt("Name")
            while True:
                candidate = self.prompt("ID")
                with server.lock:
                    if candidate not in server.users:
                        server.users[candidate] = self
                        user_id = candidate
                        break
                self.send("ID already in use.")
            self.request.settimeout(None)
            self.send("Account ready")
            chatting = False
            self.send(MENU)
            while True:
                message = self.read()
                if chatting:
                    if message == "end":
                        chatting = False
                        self.send(MENU)
                    elif message.isprintable():
                        server.broadcast(f"{self.name} [{user_id}] > {message}")
                elif message == "1":
                    with server.lock:
                        users = [f"{u.name} [{key}]" for key, u in server.users.items()]
                    self.send("Active users")
                    for user in users:
                        self.send(user)
                    self.send(MENU)
                elif message == "2":
                    chatting = True
                    self.send("Group chat. Type end to return to the menu.")
                elif message == "3":
                    self.send("Goodbye")
                    return
                else:
                    self.send(MENU)
        except (OSError, UnicodeError):
            return
        finally:
            if user_id is not None:
                with server.lock:
                    del server.users[user_id]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, choices=range(1, 65536), metavar="PORT", default=12355)
    args = parser.parse_args()
    try:
        with ChatServer((args.host, args.port)) as server:
            print(f"Listening on {args.host}:{args.port}")
            server.serve_forever()
    except KeyboardInterrupt:
        print("Server stopped.")
    except OSError as error:
        parser.exit(1, f"Server error: {error}\n")


if __name__ == "__main__":
    main()

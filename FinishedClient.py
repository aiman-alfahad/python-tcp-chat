"""Terminal client for the TCP group chat."""
import argparse
import queue
import socket
import threading


def receive(connection, events):
    try:
        with connection.makefile("r", encoding="utf-8") as stream:
            for line in stream:
                events.put(("server", line.rstrip("\n")))
    except (OSError, UnicodeError):
        pass
    finally:
        events.put(("closed", None))


def read_input(events):
    try:
        while True:
            events.put(("input", input()))
    except EOFError:
        events.put(("closed", None))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, choices=range(1, 65536), metavar="PORT", default=12355)
    args = parser.parse_args()
    events = queue.Queue()
    try:
        with socket.create_connection((args.host, args.port), timeout=10) as connection:
            connection.settimeout(None)
            threading.Thread(target=receive, args=(connection, events), daemon=True).start()
            threading.Thread(target=read_input, args=(events,), daemon=True).start()
            while True:
                source, value = events.get()
                if source == "closed":
                    print("Connection closed.")
                    return
                if source == "server":
                    print(value, flush=True)
                    continue
                data = (value + "\n").encode()
                if len(data) > 4096:
                    print("Message too long. Use up to 4095 UTF-8 bytes.")
                    continue
                connection.sendall(data)
    except KeyboardInterrupt:
        print("Disconnected.")
    except OSError as error:
        parser.exit(1, f"Connection error: {error}\n")


if __name__ == "__main__":
    main()

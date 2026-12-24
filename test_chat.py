import socket
import threading
import unittest

from FinishedServer import ChatServer


class ChatTest(unittest.TestCase):
    def connect(self, address):
        client = socket.create_connection(address, timeout=3)
        self.addCleanup(client.close)
        stream = client.makefile("r", encoding="utf-8")
        self.addCleanup(stream.close)
        self.assertEqual(stream.readline().strip(), "? Name")
        return client, stream

    def test_group(self):
        server = ChatServer(("127.0.0.1", 0))
        self.addCleanup(server.server_close)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.shutdown)
        first, a = self.connect(server.server_address)
        first.sendall("علي\n1\n2\n".encode())
        for _ in range(4):
            self.assertTrue(a.readline())
        second, b = self.connect(server.server_address)
        second.sendall(b"Sam\n1\n2\n")
        self.assertEqual(b.readline().strip(), "? ID")
        self.assertIn("already", b.readline())
        for _ in range(3):
            self.assertTrue(b.readline())
        first.sendall("مرحبا\nend\n3\n".encode())
        self.assertEqual(b.readline().strip(), "علي [1] > مرحبا")
        self.assertIn("مرحبا", a.readline())
        self.assertIn("Active users", a.readline())
        self.assertEqual(a.readline().strip(), "Goodbye")
        self.assertEqual(a.readline(), "")

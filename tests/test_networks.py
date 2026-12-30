import contextlib
import io
import socket
import threading
import unittest

from calculator import tcp_client, tcp_server, udp_client, udp_server
from calculator.expression import evaluate
from dns import client as dns_client, global_server, local_server
from web_server import client as web_client, server as web_server


def start_tcp(serve):
    server = socket.create_server(("localhost", 0))
    threading.Thread(target=serve, args=(server,), daemon=True).start()
    return server.getsockname()


def start_udp(serve, *args):
    server = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    server.bind(("localhost", 0))
    threading.Thread(target=serve, args=(server, *args), daemon=True).start()
    return server.getsockname()


class Calculator(unittest.TestCase):
    def test_examples(self):
        for text, answer in {"5+7-3+2": 11, "1+5-2+7-3": 8, "5+5*2": 15, " -4 + 1 ": -3, "2-3*2": -4}.items():
            self.assertEqual(evaluate(text), answer, text)

    def test_rejects_code_and_bad_input(self):
        for text in ("__import__('os').getcwd()", "1 2", "1+", "", "9**9", "1/0"):
            with self.assertRaises(ValueError, msg=text):
                evaluate(text)

    def test_over_tcp_and_udp(self):
        for ask, address in ((tcp_client.ask, start_tcp(tcp_server.serve)), (udp_client.ask, start_udp(udp_server.serve))):
            self.assertEqual(ask("1+5-2+7-3", address), "8")
            self.assertIn("Error", ask("__import__('os').getcwd()", address))
            self.assertEqual(ask("1+1", address), "2")  # still alive after a bad request


class WebServer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        web_server.write_result()
        cls.host, cls.port = start_tcp(web_server.serve)[:2]

    def test_serves_the_result(self):
        head, body = web_client.get(self.host, self.port, "/Result.html").split("\r\n\r\n")
        self.assertTrue(head.startswith("HTTP/1.1 200 OK"))
        self.assertEqual(body, "<html><body><h1>15</h1></body></html>")

    def test_missing_file_and_files_outside_www_are_404(self):
        for path in ("/XYZ.html", "/../server.py", "/%2e%2e/server.py", "/..%5cserver.py", "//etc/passwd", "/C:/Windows/win.ini", "/"):
            self.assertIn("404 Not Found", web_client.get(self.host, self.port, path), path)

    def test_other_methods_and_broken_requests(self):
        self.assertIn(b"405", web_server.response("POST /Result.html HTTP/1.1"))
        self.assertIn(b"400", web_server.response(""))


class Dns(unittest.TestCase):
    def test_three_scenarios(self):
        local = start_udp(local_server.serve, start_tcp(global_server.serve))
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(dns_client.resolve("www.skku.org", local), "112.124.11.23")
            self.assertEqual(dns_client.resolve("www.skku.edu", local), "212.124.11.20")
            self.assertEqual(dns_client.resolve("www.kaist.com", local), "112.24.11.12")
            self.assertEqual(dns_client.resolve("www.netflix.com", local), "Not Found")

    def test_global_server_down(self):
        with socket.create_server(("localhost", 0)) as unused:
            closed = unused.getsockname()
        local = start_udp(local_server.serve, closed)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertIn("Error", dns_client.resolve("www.skku.edu", local))
            self.assertEqual(dns_client.resolve("www.skku.org", local), "112.124.11.23")


if __name__ == "__main__":
    unittest.main()

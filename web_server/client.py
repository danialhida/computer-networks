import argparse
import socket


def get(host, port, path):
    with socket.create_connection((host, port), timeout=5) as client:
        client.sendall(f"GET {path} HTTP/1.1\r\nHost: {host}\r\nConnection: close\r\n\r\n".encode())
        with client.makefile("rb") as answer:
            return answer.read().decode()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Send one HTTP GET request")
    parser.add_argument("host", nargs="?", default="localhost")
    parser.add_argument("port", nargs="?", type=int, default=10000)
    parser.add_argument("path", nargs="?", default="/Result.html")
    args = parser.parse_args()
    print(get(args.host, args.port, args.path))

import pathlib
import socket
import urllib.parse

from calculator.expression import evaluate

HERE = pathlib.Path(__file__).resolve().parent
WWW = HERE / "www"
ADDRESS = ("localhost", 10000)


def write_result():
    answer = evaluate((HERE / "expression.txt").read_text())
    (WWW / "Result.html").write_text(f"<html><body><h1>{answer}</h1></body></html>")


def response(request_line):
    parts = request_line.split()
    if len(parts) != 3:
        return build("400 Bad Request")
    method, target, _ = parts
    if method != "GET":
        return build("405 Method Not Allowed", extra="Allow: GET\r\n")
    path = urllib.parse.unquote(target.split("?")[0]).lstrip("/")
    try:
        file = (WWW / path).resolve()
        # resolve() removes any "..", so this keeps clients inside the www folder
        if file.is_relative_to(WWW) and file.is_file():
            return build("200 OK", file.read_bytes())
    except (OSError, ValueError):
        pass  # names the file system cannot hold are simply not found
    return build("404 Not Found")


def build(status, body=None, extra=""):
    body = f"<h1>{status}</h1>".encode() if body is None else body
    head = f"HTTP/1.1 {status}\r\nContent-Type: text/html\r\nContent-Length: {len(body)}\r\n{extra}Connection: close\r\n\r\n"
    return head.encode() + body


def serve(server):
    while True:
        connection, _ = server.accept()
        with connection:
            connection.settimeout(5)
            try:
                with connection.makefile("rb") as request:
                    first = request.readline(4096).decode("latin-1")
                    for _ in range(100):  # read past the headers, so closing does not reset the connection
                        if request.readline(4096) in (b"\r\n", b"\n", b""):
                            break
                    connection.sendall(response(first))
            except OSError as error:
                print("Client dropped:", error)


if __name__ == "__main__":
    write_result()
    with socket.create_server(ADDRESS) as server:
        print(f"Open http://{ADDRESS[0]}:{ADDRESS[1]}/Result.html")
        try:
            serve(server)
        except KeyboardInterrupt:
            print("Server stopped")

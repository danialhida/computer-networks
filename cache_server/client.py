import contextlib
import pathlib
import socket

from cache_server.files import receive_file
from cache_server.local_server import ADDRESS
from common import read_line, send_line

DOWNLOADS = pathlib.Path("downloads")


@contextlib.contextmanager
def connect(address=ADDRESS):
    with socket.create_connection(address, timeout=60) as connection, connection.makefile("rwb") as stream:
        yield stream


def log_in(stream, client_id):
    send_line(stream, client_id)
    return read_line(stream) == "OK"


def calculate(stream, expression):
    send_line(stream, f"Text {expression}")
    return read_line(stream)


def download(stream, service, name, folder=DOWNLOADS):
    send_line(stream, f"{service} {name}")
    return receive_file(stream, folder, name)


def main():
    with connect() as stream:
        if not any(log_in(stream, input("Client ID: ")) for _ in range(3)):
            return print("Too many wrong IDs")
        while service := input("Text, Image or Video (Enter to stop): ").strip().capitalize():
            if service == "Text":
                print(calculate(stream, input("Expression: ")))
            elif service in ("Image", "Video"):
                try:
                    print("Saved", download(stream, service, input("Name without extension: ")))
                except FileNotFoundError as error:
                    print(error)


if __name__ == "__main__":
    main()

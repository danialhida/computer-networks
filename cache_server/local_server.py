import pathlib
import socket

from cache_server import global_server
from cache_server.files import receive_file, send_file
from calculator.expression import reply
from common import IMAGES, NAME, VIDEOS, find_file, read_line, send_line, serve

ADDRESS = ("localhost", 8000)
FOLDER = pathlib.Path(__file__).parent / "local_files"
CLIENT_IDS = pathlib.Path(__file__).parent / "client_ids.txt"


def log_in(stream):
    known = {int(line, 2) for line in CLIENT_IDS.read_text().split()}  # one binary number per line
    for _ in range(3):
        answer = read_line(stream)
        if answer.isdecimal() and int(answer) in known:
            send_line(stream, "OK")
            return True
        send_line(stream, "Unknown client ID")
    return False


def handle(stream, folder=FOLDER, global_address=global_server.ADDRESS):
    if not log_in(stream):
        return
    while request := read_line(stream):
        service, _, value = request.partition(" ")
        if service == "Text":
            send_line(stream, reply(value.encode()).decode())
        elif service in ("Image", "Video"):
            path = find_file(folder, value, IMAGES if service == "Image" else VIDEOS)
            if service == "Video" and not path and NAME.fullmatch(value):
                path = fetch(value, folder, global_address)
            if path:
                send_file(stream, path)
            else:
                send_line(stream, "Not found")
        else:
            send_line(stream, "Unknown service")


def fetch(name, folder, global_address):
    """Get a video from the global server and keep it for the next client."""
    try:
        with socket.create_connection(global_address, timeout=60) as connection, connection.makefile("rwb") as stream:
            send_line(stream, name)
            return receive_file(stream, folder, name)
    except OSError as error:
        print("Global server:", error)
        return None


if __name__ == "__main__":
    FOLDER.mkdir(exist_ok=True)
    with socket.create_server(ADDRESS) as server:
        print("The local server is ready on port", ADDRESS[1])
        serve(server, handle)

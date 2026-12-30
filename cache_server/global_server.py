import pathlib
import socket

from cache_server.files import send_file
from common import VIDEOS, find_file, read_line, send_line, serve

ADDRESS = ("localhost", 9000)
FOLDER = pathlib.Path(__file__).parent / "global_files"


def handle(stream, folder=FOLDER):
    path = find_file(folder, read_line(stream), VIDEOS)
    if path:
        send_file(stream, path)
    else:
        send_line(stream, "Not found")


if __name__ == "__main__":
    FOLDER.mkdir(exist_ok=True)
    with socket.create_server(ADDRESS) as server:
        print("The global server is ready on port", ADDRESS[1])
        serve(server, handle)

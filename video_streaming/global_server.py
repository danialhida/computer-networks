import pathlib
import socket

from common import VIDEOS, find_file, read_line, serve
from video_streaming.frames import send_video, write_block

ADDRESS = ("localhost", 9000)
FOLDER = pathlib.Path(__file__).parent / "global_videos"


def handle(stream, folder=FOLDER):
    name = read_line(stream)
    path = find_file(folder, name, VIDEOS)
    if path:
        send_video(stream, str(path))
    elif name == "live":
        send_video(stream, 0)
    else:
        write_block(stream, b"Not found")


if __name__ == "__main__":
    FOLDER.mkdir(exist_ok=True)
    with socket.create_server(ADDRESS) as server:
        print("The global server is ready on port", ADDRESS[1])
        serve(server, handle)

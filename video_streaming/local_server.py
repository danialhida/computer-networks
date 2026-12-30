import os
import pathlib
import socket
import uuid

import cv2
import numpy as np

from common import NAME, VIDEOS, find_file, read_line, send_line, serve
from video_streaming import global_server
from video_streaming.frames import SIZE, read_block, send_video, write_block

ADDRESS = ("localhost", 8000)
FOLDER = pathlib.Path(__file__).parent / "local_videos"


def handle(stream, folder=FOLDER, global_address=global_server.ADDRESS):
    name = read_line(stream)
    path = find_file(folder, name, VIDEOS)
    if path:
        return send_video(stream, str(path))
    if not NAME.fullmatch(name):
        return write_block(stream, b"Not found")
    try:
        connection = socket.create_connection(global_address, timeout=60)
    except OSError:
        return write_block(stream, b"The global server is not available")
    with connection, connection.makefile("rwb") as source:
        send_line(source, name)
        status = read_block(source)
        write_block(stream, status)
        if status == b"OK" and name == "live":
            while picture := read_block(source):
                write_block(stream, picture)
        elif status == b"OK":
            pass_on_and_save(source, stream, folder / f"{name}.mp4")
        else:
            return
    write_block(stream, b"")


def pass_on_and_save(source, stream, target):
    # shortcut: saved copies always play at 20 frames per second, send the real rate if speed matters
    unfinished = target.with_name(f"{uuid.uuid4().hex}.part.mp4")
    writer = cv2.VideoWriter(str(unfinished), cv2.VideoWriter_fourcc(*"mp4v"), 20.0, SIZE)
    try:
        while picture := read_block(source):
            writer.write(cv2.imdecode(np.frombuffer(picture, np.uint8), cv2.IMREAD_COLOR))
            write_block(stream, picture)
        writer.release()
        os.replace(unfinished, target)  # only a complete video gets its real name
    finally:
        writer.release()
        unfinished.unlink(missing_ok=True)


if __name__ == "__main__":
    FOLDER.mkdir(exist_ok=True)
    with socket.create_server(ADDRESS) as server:
        print("The local server is ready on port", ADDRESS[1])
        serve(server, handle)

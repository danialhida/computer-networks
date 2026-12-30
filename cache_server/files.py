"""Sends files with their size first, so the receiver knows exactly where a file ends."""
import os
import shutil
import uuid

from common import IMAGES, VIDEOS, read_line, send_line


def send_file(stream, path):
    with path.open("rb") as file:
        send_line(stream, f"OK {os.fstat(file.fileno()).st_size} {path.suffix}")
        shutil.copyfileobj(file, stream)
        stream.flush()


def receive_file(stream, folder, name):
    answer = read_line(stream).split()
    if len(answer) != 3 or answer[0] != "OK" or not answer[1].isdecimal() or answer[2] not in VIDEOS + IMAGES:
        raise FileNotFoundError(" ".join(answer) or "no answer")
    remaining, target = int(answer[1]), folder / (name + answer[2])
    folder.mkdir(parents=True, exist_ok=True)
    unfinished = folder / f"{uuid.uuid4().hex}.part"
    try:
        with unfinished.open("wb") as file:
            while remaining:
                data = stream.read(min(65536, remaining))
                if not data:
                    raise ConnectionError("the file stopped before the end")
                file.write(data)
                remaining -= len(data)
        os.replace(unfinished, target)  # only a complete file gets its real name
    finally:
        unfinished.unlink(missing_ok=True)
    return target

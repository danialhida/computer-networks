"""Sends video as separate JPEG pictures. Every block starts with its length, and an empty block ends the video."""
import struct

import cv2

SIZE = (640, 360)
MAX_BLOCK = 10_000_000


def write_block(stream, data):
    stream.write(struct.pack("!I", len(data)) + data)
    stream.flush()


def read_block(stream):
    header = stream.read(4)
    length = struct.unpack("!I", header)[0] if len(header) == 4 else MAX_BLOCK + 1
    data = stream.read(length) if length <= MAX_BLOCK else b""
    if len(data) != length:
        raise ConnectionError("the video stopped before the end")
    return data


def send_video(stream, source):
    """Source is a file path, or 0 for the webcam."""
    video = cv2.VideoCapture(source)
    try:
        if not video.isOpened():
            return write_block(stream, b"Cannot open the video")
        write_block(stream, b"OK")
        while True:
            more, frame = video.read()
            if not more:
                return write_block(stream, b"")
            _, picture = cv2.imencode(".jpg", cv2.resize(frame, SIZE), [cv2.IMWRITE_JPEG_QUALITY, 80])
            write_block(stream, picture.tobytes())
    finally:
        video.release()

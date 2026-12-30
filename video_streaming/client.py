import socket
import time

import cv2
import numpy as np

from common import send_line
from video_streaming.frames import read_block
from video_streaming.local_server import ADDRESS


def watch(name, address=ADDRESS):
    """Yield the pictures of a video one by one."""
    with socket.create_connection(address, timeout=60) as connection, connection.makefile("rwb") as stream:
        send_line(stream, name)
        status = read_block(stream)
        if status != b"OK":
            raise FileNotFoundError(status.decode(errors="replace"))
        while picture := read_block(stream):
            yield cv2.imdecode(np.frombuffer(picture, np.uint8), cv2.IMREAD_COLOR)


if __name__ == "__main__":
    try:
        for frame in watch(input("Video name, or live for the webcam: ")):
            cv2.putText(frame, time.strftime("%Y-%m-%d %H:%M:%S"), (10, 30), cv2.FONT_HERSHEY_PLAIN, 0.7, (0, 0, 255), 2)
            cv2.imshow("Video (Esc to stop)", frame)
            if cv2.waitKey(1) == 27:
                break
    except OSError as error:
        print(error)
    cv2.destroyAllWindows()

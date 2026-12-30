"""What the video streaming and cache servers share."""
import re
import threading

VIDEOS = (".mp4", ".avi", ".mov", ".mkv", ".flv", ".wmv", ".m4v")
IMAGES = (".png", ".jpeg", ".jpg")
NAME = re.compile(r"[\w-]{1,100}", re.ASCII)


def find_file(folder, name, extensions):
    """Find name plus a known extension. The name comes from a client, so it may not contain dots or slashes."""
    if NAME.fullmatch(name):
        for extension in extensions:
            path = folder / (name + extension)
            if path.is_file():
                return path
    return None


def send_line(stream, text):
    stream.write(text.encode() + b"\n")
    stream.flush()


def read_line(stream):
    return stream.readline(1024).decode(errors="replace").strip()


def serve(server, handle):
    """Give every client its own thread, so a long video does not block the others."""

    def run(connection):
        with connection:
            connection.settimeout(60)
            try:
                with connection.makefile("rwb") as stream:
                    handle(stream)
            except OSError as error:
                print("Client dropped:", error)

    while True:
        connection, _ = server.accept()
        threading.Thread(target=run, args=(connection,), daemon=True).start()

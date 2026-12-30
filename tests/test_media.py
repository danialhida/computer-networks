import functools
import pathlib
import socket
import tempfile
import threading
import unittest

import cv2
import numpy as np

import common
from cache_server import client as cache_client, global_server as cache_global, local_server as cache_local
from video_streaming import client as video_client, global_server as video_global, local_server as video_local
from video_streaming.frames import write_block


def start(handle, **options):
    server = socket.create_server(("localhost", 0))
    threading.Thread(target=common.serve, args=(server, functools.partial(handle, **options)), daemon=True).start()
    return server.getsockname()


class TwoFolders(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(folder.cleanup)
        self.near, self.far = pathlib.Path(folder.name, "near"), pathlib.Path(folder.name, "far")
        self.near.mkdir()
        self.far.mkdir()


class VideoStreaming(TwoFolders):
    def setUp(self):
        super().setUp()
        writer = cv2.VideoWriter(str(self.far / "clip.mp4"), cv2.VideoWriter_fourcc(*"mp4v"), 20.0, (640, 360))
        for shade in range(0, 250, 25):
            writer.write(np.full((360, 640, 3), shade, np.uint8))
        writer.release()

    def test_video_comes_from_the_global_server_and_is_then_kept(self):
        address = start(video_local.handle, folder=self.near, global_address=start(video_global.handle, folder=self.far))
        first = list(video_client.watch("clip", address))
        self.assertEqual((len(first), first[0].shape), (10, (360, 640, 3)))
        self.assertLess(first[0].mean(), first[-1].mean())
        (self.far / "clip.mp4").unlink()
        self.assertEqual(len(list(video_client.watch("clip", address))), 10)

    def test_missing_names_and_other_folders(self):
        address = start(video_local.handle, folder=self.near, global_address=start(video_global.handle, folder=self.far))
        for name in ("nothing", "../far/clip", ""):
            with self.assertRaises(FileNotFoundError, msg=name):
                list(video_client.watch(name, address))

    def test_a_video_that_stops_halfway_is_not_kept(self):
        def broken(stream):
            common.read_line(stream)
            write_block(stream, b"OK")
            write_block(stream, cv2.imencode(".jpg", np.zeros((360, 640, 3), np.uint8))[1].tobytes())

        address = start(video_local.handle, folder=self.near, global_address=start(broken))
        with self.assertRaises(ConnectionError):
            list(video_client.watch("clip", address))
        self.assertEqual(list(self.near.iterdir()), [])


class CacheServer(TwoFolders):
    def setUp(self):
        super().setUp()
        # the old end marker inside the file used to cut it short
        self.video = b"start<EOF>" * 50_000 + b"Not Exist"
        (self.far / "film.mp4").write_bytes(self.video)
        (self.near / "photo.jpg").write_bytes(b"picture")
        self.address = start(cache_local.handle, folder=self.near, global_address=start(cache_global.handle, folder=self.far))
        self.downloads = self.near.parent / "downloads"

    def test_all_services_for_two_clients_at_once(self):
        with cache_client.connect(self.address) as first, cache_client.connect(self.address) as second:
            for stream in (second, first):
                self.assertTrue(cache_client.log_in(stream, "12345"))
                self.assertEqual(cache_client.calculate(stream, "5+7-3+2"), "11")
                self.assertIn("Error", cache_client.calculate(stream, "__import__('os').getcwd()"))
                self.assertEqual(cache_client.download(stream, "Image", "photo", self.downloads).read_bytes(), b"picture")
                self.assertEqual(cache_client.download(stream, "Video", "film", self.downloads).read_bytes(), self.video)
                for name in ("nothing", "../far/film"):
                    with self.assertRaises(FileNotFoundError):
                        cache_client.download(stream, "Video", name, self.downloads)
        self.assertEqual((self.near / "film.mp4").read_bytes(), self.video)

    def test_three_wrong_ids_end_the_connection(self):
        with cache_client.connect(self.address) as stream:
            for guess in ("1", "abc", ""):
                self.assertFalse(cache_client.log_in(stream, guess))
            try:
                self.assertEqual(cache_client.calculate(stream, "1+1"), "")
            except OSError:
                pass  # the closed connection can also show up as a reset


if __name__ == "__main__":
    unittest.main()

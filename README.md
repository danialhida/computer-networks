# Computer Networks

Socket programs in plain Python, first written for a university networks course and later reviewed and fixed.

- **calculator**: a client sends a sum such as `5+7-3+2` and the server replies with the answer, over TCP and over UDP.
- **web_server**: a small HTTP server that works out the sum in `expression.txt` and serves it as a web page.
- **dns**: a local server answers over UDP. If it does not know a name, it asks a global server over TCP.
- **video_streaming**: a client plays a video served by a local server; if the local server does not have it, it fetches the video from a global server and keeps a copy (homework 5).
- **cache_server**: clients log in with an ID, then ask for text answers, images or videos; the local server caches videos from the global server (homework 6).

## Run it

Run these from this folder with Python 3.9 or newer. Start each server in its own terminal.

```
python -m calculator.tcp_server      then  python -m calculator.tcp_client
python -m calculator.udp_server      then  python -m calculator.udp_client
python -m web_server.server          then  python -m web_server.client localhost 10000 /Result.html
python -m dns.global_server  and  python -m dns.local_server  then  python -m dns.client
python -m video_streaming.global_server  and  python -m video_streaming.local_server  then  python -m video_streaming.client
python -m cache_server.global_server  and  python -m cache_server.local_server  then  python -m cache_server.client
```

Tests: `python -m unittest discover -s tests -t .`

## What I fixed after submitting

The first commit is the work as handed in. The next one fixes these problems:

| Problem | Fix |
|---|---|
| The servers ran client text through `eval()`, so anyone who connected could run code | A small parser that only accepts whole numbers with `+`, `-` and `*` |
| `GET /../file` returned files outside the web folder | Paths are resolved and must stay inside `www/` |
| HTTP replies had no blank line after the headers | Correct headers, with a length and 400, 404 and 405 replies |
| The web client ignored its host, port and path arguments | It reads them from the command line |
| The DNS client never saved its answer, and a missing record file or a stopped global server caused a crash | It writes `result.txt`, and failures come back as an error message |
| A client that sent nothing could block a server forever | Timeouts on every TCP connection |
| The video and cache servers ran client text through `eval()`, and used a file name from the client to open any path | They reuse the calculator's safe parser, and a file name may hold only letters, digits, `-` and `_` |
| A client ID of the right length was accepted without a check, then `break` left the login loop either way, so any ID got in | The ID must be in the list, and three wrong tries end the connection |
| Videos and files were split on an `<EOF>` marker that could appear in the data, so downloads were cut short | Each block is sent with its length first |
| A half-received video was saved under its real name and served to the next client | It is written to a temporary name and renamed only when complete |
| One slow client blocked everyone, and `os.chdir` meant two clients at once clashed | Each client runs in its own thread and nothing changes the working directory |

## Limits

The servers listen on localhost only. The DNS servers use a simple text message, not the real DNS format.

The video and cache servers need `opencv-python` and `numpy` (`pip install -r requirements.txt`). The real videos, images and the client ID list are not included; `cache_server/client_ids.txt` holds two example IDs (12345 works).

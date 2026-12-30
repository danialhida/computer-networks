# Computer Networks

Socket programs in plain Python, first written for a university networks course and later reviewed and fixed.

- **calculator**: a client sends a sum such as `5+7-3+2` and the server replies with the answer, over TCP and over UDP.
- **web_server**: a small HTTP server that works out the sum in `expression.txt` and serves it as a web page.
- **dns**: a local server answers over UDP. If it does not know a name, it asks a global server over TCP.

## Run it

Run these from this folder with Python 3.9 or newer. Start each server in its own terminal.

```
python -m calculator.tcp_server      then  python -m calculator.tcp_client
python -m calculator.udp_server      then  python -m calculator.udp_client
python -m web_server.server          then  python -m web_server.client localhost 10000 /Result.html
python -m dns.global_server  and  python -m dns.local_server  then  python -m dns.client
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

## Limits

The servers handle one client at a time and listen on localhost only. The DNS servers use a simple text message, not the real DNS format.

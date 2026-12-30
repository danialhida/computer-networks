import socket

from dns.local_server import ADDRESS
from dns.records import HERE


def resolve(domain, address=ADDRESS):
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as client:
        client.settimeout(10)
        client.connect(address)
        client.send(domain.encode())
        return client.recv(2048).decode()


if __name__ == "__main__":
    result = resolve((HERE / "domain.txt").read_text().strip())
    print("Result:", result)
    (HERE / "result.txt").write_text(result)

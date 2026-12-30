import socket

from dns import global_server
from dns.records import load

ADDRESS = ("localhost", 8000)


def ask_global(domain, address):
    with socket.create_connection(address, timeout=3) as connection:
        connection.sendall(domain.encode() + b"\n")
        with connection.makefile("rb") as answer:
            return answer.read().decode()


def lookup(domain, global_address):
    try:
        return load("local_dns.txt").get(domain) or ask_global(domain, global_address)
    except OSError as error:  # the global server is down: tell the client instead of crashing
        return f"Error: {error}"


def serve(server, global_address=global_server.ADDRESS):
    while True:
        message, client_address = server.recvfrom(2048)
        domain = message.decode(errors="replace").strip()
        value = lookup(domain, global_address)
        print(client_address, repr(domain), "->", value)
        server.sendto(value.encode(), client_address)


if __name__ == "__main__":
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as server:
        server.bind(ADDRESS)
        print("Local DNS is ready on port", ADDRESS[1])
        try:
            serve(server)
        except KeyboardInterrupt:
            print("Server stopped")

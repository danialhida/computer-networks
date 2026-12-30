import socket

from calculator.expression import reply

ADDRESS = ("localhost", 10000)


def serve(server):
    while True:
        message, client_address = server.recvfrom(2048)
        server.sendto(reply(message), client_address)


if __name__ == "__main__":
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as server:
        server.bind(ADDRESS)
        print("The UDP server is ready on port", ADDRESS[1])
        try:
            serve(server)
        except KeyboardInterrupt:
            print("Server stopped")

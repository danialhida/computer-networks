import socket

from calculator.expression import reply

ADDRESS = ("localhost", 10000)
MAX_REQUEST = 1024


def serve(server):
    while True:
        connection, _ = server.accept()
        with connection:
            connection.settimeout(5)  # one silent client must not block everyone else
            try:
                with connection.makefile("rb") as request:
                    connection.sendall(reply(request.readline(MAX_REQUEST)))
            except OSError as error:
                print("Client dropped:", error)


if __name__ == "__main__":
    with socket.create_server(ADDRESS) as server:
        print("The TCP server is ready on port", ADDRESS[1])
        try:
            serve(server)
        except KeyboardInterrupt:
            print("Server stopped")

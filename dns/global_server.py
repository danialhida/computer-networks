import socket

from dns.records import load

ADDRESS = ("localhost", 9000)


def serve(server):
    while True:
        connection, client_address = server.accept()
        with connection:
            connection.settimeout(5)
            try:
                with connection.makefile("rb") as request:
                    domain = request.readline(1024).decode(errors="replace").strip()
                value = load("global_com_dns.txt", "global_edu_dns.txt").get(domain, "Not Found")
                print(client_address, repr(domain), "->", value)
                connection.sendall(value.encode())
            except OSError as error:
                print("Client dropped:", error)


if __name__ == "__main__":
    with socket.create_server(ADDRESS) as server:
        print("Global DNS is ready on port", ADDRESS[1])
        try:
            serve(server)
        except KeyboardInterrupt:
            print("Server stopped")

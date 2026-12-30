import socket

from calculator.udp_server import ADDRESS


def ask(expression, address=ADDRESS):
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as client:
        client.settimeout(5)  # UDP can lose the packet, so never wait forever
        client.connect(address)
        client.send(expression.encode())
        return client.recv(2048).decode()


if __name__ == "__main__":
    result = ask(input("Type the expression here: "))
    print(result)
    with open("result.txt", "w") as file:
        file.write(result)

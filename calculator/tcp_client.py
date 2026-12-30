import socket

from calculator.tcp_server import ADDRESS


def ask(expression, address=ADDRESS):
    with socket.create_connection(address, timeout=5) as client:
        client.sendall(expression.encode() + b"\n")  # the newline tells the server the message is complete
        with client.makefile("rb") as answer:
            return answer.read().decode()


if __name__ == "__main__":
    result = ask(input("Type the expression here: "))
    print(result)
    with open("result.txt", "w") as file:
        file.write(result)

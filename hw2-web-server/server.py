# import socket module
from socket import *

server_socket = socket(AF_INET, SOCK_STREAM)
# Prepare a server socket
server_name = 'localhost'  # Want to access from this machine only not from internet
server_port = 10000  # Can use between 1024 to 49151 because it registered port
server_socket.bind((server_name, server_port))
server_socket.listen(1)  # Parameter specifies the maximum number of queued connections (backlog)
print("The server is ready to receive.")


while True:
    # Establish the connection
    connectionSocket, addr = server_socket.accept()

    # Read expression from expression.txt file
    try:
        with open("expression.txt", "r") as file:
            equation = file.read()
    except Exception as e:
        print("Error:", e)


    # Solve expression in .txt file 
    result = eval(equation)

    # Save result to requestedFile.html file
    with open("Result.html", "w") as file:
        file.write("<html>")
        file.write("<body>")
        file.write("<h1>")
        file.write(str(result))
        file.write("</h1>")
        file.write("</body>")
        file.write("</html>")
        
    

    try:
        message = connectionSocket.recv(1024).decode()
        filename = message.split()[1]
        f = open(filename[1:],"rb")
        outputdata = f.readlines()
        f.close()

        # Send one HTTP status line into socket
        connectionSocket.send("HTTP/1.1 200 OK\r\n".encode())

        # Send the content of the requested file to the client
        for i in range(0, len(outputdata)):
            connectionSocket.send(outputdata[i])
        connectionSocket.close()
        print("OK!")
    except IOError:
        # Send response message for file not found
        connectionSocket.send("HTTP/1.1 404 Not Found\r\n".encode())
        # Close client socket
        connectionSocket.close()

server_socket.close()

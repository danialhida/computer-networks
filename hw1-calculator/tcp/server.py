#import libraries
from socket import *

#Define the server name and port number
server_name = 'localhost'  # Want to access from this machine only not from internet
server_port = 10000  # Can use between 1024 to 49151 because it registered port

#Create the server socket
server_socket = socket(AF_INET, SOCK_STREAM) #tcp because use stream


# bind the socket to our local address
server_socket.bind((server_name, server_port))
server_socket.listen(1)  # Parameter specifies the maximum number of queued connections (backlog)
print("The server is ready to receive.")


#Wait for an expression from client, calculate it, and send the answer to the client
try:
    while True:
        connection_socket, client_address = server_socket.accept()
        expression = connection_socket.recv(1024).decode()

        try:
            result = str(eval(expression)) # can evaluate the expression by using eval function
        except Exception as e:
            result = "Error: " + str(e)


        connection_socket.send(result.encode())

        connection_socket.close()
except KeyboardInterrupt:
    print("Press Ctrl-C to terminate with statement")
    pass


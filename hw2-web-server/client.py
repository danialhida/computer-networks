#import libraries
from socket import *

#Define the address and port number
server_address = 'localhost'  # Want to access from this machine only not from internet
server_port = 10000  # Can use between 1024 to 49151 because it registered port

#Create the client socket
client_socket = socket(AF_INET, SOCK_STREAM)
client_socket.connect((server_address, server_port))

#Get input from the user then send to the server
message = "GET /Result.html HTTP/1.1"

#Send the expression to the server
client_socket.send(message.encode())

#Receive the answer from the server
while True:
    try:
        respond = client_socket.recv(1024).decode()
        if not respond:
            break  # Exit the loop if the client closes the connection
        print(respond)
    except ConnectionResetError:
        print("Connection closed by the client.")
        break  # Exit the loop if the connection is closed by the client

#Close the socket. The process terminates  
client_socket.close()

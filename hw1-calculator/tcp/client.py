#Import libraries
from socket import *

#Define the address and port number
server_address = 'localhost'  # Want to access from this machine only not from internet
server_port = 10000  # Can use between 1024 to 49151 because it registered port

#Create the client socket
client_socket = socket(AF_INET, SOCK_STREAM)
client_socket.connect((server_address, server_port))

#Get input from the user then send to the server
exp = input("Type the expression here: ")

#Send the expression to the server
client_socket.send(exp.encode())

#Receive the answer from the server, print it, and save to the file name "result.txt"
result = client_socket.recv(1024).decode()
try:
    with open("result.txt", "w") as file:
        file.write(result)
except Exception as e:
    print("Error:", e)

#Close the socket. The process terminates  
client_socket.close()

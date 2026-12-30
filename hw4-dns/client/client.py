#import libraries
from socket import *

#Define the address and port number
server_address = 'localhost'  # Want to access from this machine only not from internet
server_port = 8000  # Can use between 1024 to 49151 because it registered port

#Create the client socket
client_socket = socket(AF_INET, SOCK_DGRAM)

#Get input from the user then send to the server
try:
    with open("domain.txt", "r") as file:
        urllink = file.read()
except Exception as e:
    print("Error:", e)

#Send the expression to the server
client_socket.sendto(urllink.encode(), (server_address, server_port))

#Receive the answer from the server
result, server_address = client_socket.recvfrom(2048)
result = result.decode()
print("Result:\t"+result)

#Close the socket. The process terminates  
client_socket.close()

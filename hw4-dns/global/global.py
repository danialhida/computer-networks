# import socket module
from socket import *

server_socket = socket(AF_INET, SOCK_STREAM)
# Prepare a server socket
server_name = 'localhost'  # Want to access from this machine only not from internet
server_port = 9000  # Can use between 1024 to 49151 because it registered port
server_socket.bind((server_name, server_port))
server_socket.listen(1)  # Parameter specifies the maximum number of queued connections (backlog)
print("Waiting for clients to connect...")


while True:
    # Establish the connection
    connection_socket, client_address = server_socket.accept()
    print("Client connected.")
    client_name , client_port = client_address
    print("Received packet from: "+client_name+":"+ str(client_port))
    urllink = connection_socket.recv(1024).decode()
    print("Data "+urllink)

    try:
        with open("global_com_dns.txt", "r") as file:
                com = {}

                for line in file.readlines():
                    key, value = line.strip().split(' ')
                    com[key] = value
                
        with open("global_edu_dns.txt", "r") as file:        
                edu = {}

                for line in file.readlines():
                    key, value = line.strip().split(' ')
                    edu[key] = value 
        
        if urllink in com:
    # Key exists, retrieve its value
            value = com[urllink]
            print("Received domain: "+urllink)
            print("Sent IP address: "+value)

        elif urllink in edu:
            value = edu[urllink]
            print("Received domain: "+urllink)
            print("Sent IP address: "+value)
        
        else:
            value = "Not found"
        
        connection_socket.send(value.encode())
        connection_socket.close()
    
    except IOError:
        # Close client socket
        connection_socket.close()

server_socket.close()

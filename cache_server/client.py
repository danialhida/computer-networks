#import libraries
from socket import *

import socket

# Server address and port
server_name = '127.0.0.1'  # Replace with the server IP address
server_port = 8000
server_address = (server_name, server_port)

# Create a TCP socket
client_socket = socket.socket(AF_INET, SOCK_STREAM)
client_socket.connect(server_address)

# Request a video file (without extension)
while True:
    message = client_socket.recv(1024).decode()
    print(message)
    if(message == "Authentication Successful"):
        break
    passw = input("")
    client_socket.send(passw.encode())
    
while True:    
    message = client_socket.recv(1024).decode()
    print(message)
    choice = input("")
    client_socket.send(choice.encode())
    client_input = client_socket.recv(1024).decode()
    request = input(client_input)

    if(choice == "Text"):
        client_socket.send(request.encode())
        result = client_socket.recv(1024).decode()
        print("Result of Expression: "+result)
    elif(choice == "Video"):
        client_socket.send(request.encode())
        video = open(request + ".mp4", "wb")
        while True:
            packet = client_socket.recv(4096)
            if packet.endswith(b"<EOF>"):
                video.write(packet[:-5])
                break
            elif packet.endswith(b"Not Exist"):
                print("Not Exist")
                break
            video.write(packet)
        video.close
        print("Data Received : " + request)

    elif(choice == "Image"):
        client_socket.send(request.encode())
        images = open(request + ".jpg", "wb")
        while True:
            packet = client_socket.recv(4096)
            if packet.endswith(b"<EOF>"):
                images.write(packet[:-5])
                break
            images.write(packet)
        images.close()
        print("Data Received : " + request)
client_socket.close()

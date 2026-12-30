# import socket module
from socket import *
import os

def get_file_extension(file_name):
    video_directory = "videos"
    os.chdir(video_directory)
    video_extensions = ['.mp4', '.avi', '.mov', '.mkv', '.flv', '.wmv', '.m4v']
    for ext in video_extensions:
        if os.path.exists(file_name + ext):
            return ext
    return None

def send_data(connection_socket, data_path):
    with open(data_path, "rb") as file:
        while True:
            data = file.read(2048)
            if not data:
                break
            connection_socket.sendall(data) 
        connection_socket.sendall(b"<EOF>")
        file.close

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
     
    video_messages = connection_socket.recv(1024).decode()
    video_extension = get_file_extension(video_messages)
    if video_extension is not None:
        print("Client", client_address, "connected!")
        video_path = video_messages + video_extension
        send_data(connection_socket, video_path)
        os.chdir("..")
    else:
        connection_socket.sendall(b"Not Exist")
        os.chdir("..")
    connection_socket.close()
server_socket.close()

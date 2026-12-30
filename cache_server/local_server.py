from socket import *
import os

def binary_to_integer(binary_str):
    decimal_value = int(binary_str, 2)
    return decimal_value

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
        connection_socket.sendall(b"<EOF>")  # Send end-of-file marker
        file.close

server_socket = socket(AF_INET, SOCK_STREAM)
server_name = '127.0.0.1'
server_port = 8000
server_socket.bind((server_name, server_port))
server_socket.listen(1)

print("Host IP:", server_name)
print("Listening at", (server_name, server_port))

while True:
    connection_socket, client_address = server_socket.accept()
    print(client_address)
    password = []

    with open("ID_authen_binary.txt", "r") as file:
        for line in file:
            binary_str = line.strip()
            integer_value = binary_to_integer(binary_str)
            password.append(integer_value)

    
    connection_socket.send("Client ID :".encode())

    counter = 0
    for i in range(3):
        message = connection_socket.recv(1024).decode()
        message_integer = int(message)
        if message_integer in password:
            connection_socket.send("Authentication Successful".encode())
            break
        else:
            connection_socket.send("Invalid password".encode())
            counter += 1

    if(counter == 3):
        connection_socket.send("Connection closed down by server".encode())
        connection_socket.close()
    
    while True:
        connection_socket.send("Available Services:\nText\nImage\nVideo".encode())
        message = connection_socket.recv(1024).decode()
        print("Request from client:", message)

        if(message == "Text"):
            connection_socket.send("Equation : ".encode())
            equation = connection_socket.recv(1024).decode()
            result = eval(equation)
            result_string = str(result)
            connection_socket.send(result_string.encode())

        elif(message == "Image"):
            connection_socket.send("Images :".encode())
            images_message = connection_socket.recv(1024).decode()
            image_directory = "images"
            os.chdir(image_directory)
            images_extensions = ['.png', '.jpeg', '.jpg']
            for ext in images_extensions:
                if os.path.exists(images_message + ext):
                    image_path = images_message + ext
                    send_data(connection_socket, image_path)
                else:
                    connection_socket.sendall(b"Not Exist")
            os.chdir("..")

        elif(message == "Video"):
            connection_socket.send("Videos :".encode())
            video_messages = connection_socket.recv(1024).decode()
            video_extension = get_file_extension(video_messages)
            if video_extension is not None:
                video_path = video_messages + video_extension
                send_data(connection_socket, video_path)
                os.chdir("..")
            else:
                client_socket = socket(AF_INET, SOCK_STREAM)
                global_address = 'localhost'
                global_port = 9000
                client_socket.connect((global_address, global_port))
                client_socket.send(video_messages.encode())

                video = open(video_messages + ".mp4", "wb")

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
                print("Data Received from Global Server: "+video_messages)
                client_socket.close()
                os.chdir("..")
                video_extension = get_file_extension(video_messages)
                if video_extension is not None:
                    video_path = video_messages + video_extension
                    send_data(connection_socket, video_path)
                else:
                    connection_socket.sendall(b"Not Exist")
                os.chdir("..")
                
        else:
            connection_socket.send("Error Services\n".encode())

    connection_socket.close()   
server_socket.close()

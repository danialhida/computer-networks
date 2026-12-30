import cv2
import numpy as np
import pickle
import struct
import os
import time
from socket import *

def get_file_extension(file_name):
    video_extensions = ['.mp4', '.avi', '.mov', '.mkv', '.flv', '.wmv', '.m4v']
    for ext in video_extensions:
        if os.path.exists(file_name + ext):
            return ext
    return None

def send_video(connection_socket, video_path):
    video = cv2.VideoCapture(video_path)
    while True:
        result, frame = video.read()
        if not result:
            break
        width = 640  # New width
        height = 360  # New height
        quality = 80  # JPEG quality (0-100), lower means more compression

        # Resize the frame to a lower resolution
        resized_frame = cv2.resize(frame, (width, height))

        # Encode the resized frame to JPEG with specified quality
        encode_param = [int(cv2.IMWRITE_JPEG_QUALITY), quality]
        ret, encoded_frame = cv2.imencode('.jpg', resized_frame, encode_param)
        

        if not ret:
            break
        
        data = pickle.dumps(encoded_frame)
        message_size = struct.pack("L", len(data))
        connection_socket.sendall(message_size + data)
        np_frame = np.frombuffer(encoded_frame, dtype=np.uint8)
        frame = cv2.imdecode(np_frame, cv2.IMREAD_COLOR)
        cv2.imshow("Local_Stream", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
                break

        # Release the capture and close the socket
    video.release()
    cv2.destroyAllWindows()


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
    message = connection_socket.recv(1024).decode()
    print("Request from client:", message)

    video_extension = get_file_extension(message)
    if video_extension is not None:
        print("Client", client_address, "connected!")
        video_path = message + video_extension
        send_video(connection_socket, video_path)
    else:
        if message == "live":
            client_socket = socket(AF_INET, SOCK_STREAM)
            global_address = 'localhost'
            global_port = 9000
            client_socket.connect((global_address, global_port))
            client_socket.send(message.encode())

            data = b""
            payload_size = struct.calcsize("L")

            while True:
            # Retrieve message size
                while len(data) < payload_size:
                    packet = client_socket.recv(2048)
                    if not packet:
                        break
                    data += packet

                

                packed_msg_size = data[:payload_size]
                data = data[payload_size:]
                msg_size = struct.unpack("L", packed_msg_size)[0]

            # Retrieve all data based on message size
                while len(data) < msg_size:
                    data += client_socket.recv(2048)

                message_size = struct.pack("L", len(data))
                connection_socket.sendall(message_size + data)
                frame_data = data[:msg_size]
                data = data[msg_size:]  

    # Deserialize frame
                frame = pickle.loads(frame_data)


                np_frame = np.frombuffer(frame, dtype=np.uint8)
                frame = cv2.imdecode(np_frame, cv2.IMREAD_COLOR)

                # Overlay current OS time on the frame
                current_time = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime())
                frame = cv2.putText(frame, current_time, (10, 30), cv2.FONT_HERSHEY_PLAIN, 0.7, (0, 0, 255), 2)

                # Display frame
                cv2.imshow("Local_Live_Stream", frame)
                if cv2.waitKey(1) == 27:  # Press 'Esc' key to exit
                    break
            cv2.destroyAllWindows()
            client_socket.close()
        else:
            client_socket = socket(AF_INET, SOCK_STREAM)
            global_address = 'localhost'
            global_port = 9000
            client_socket.connect((global_address, global_port))
            client_socket.send(message.encode())
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            ext = ".mp4"
            output = message + ext
            out = cv2.VideoWriter(output, fourcc, 20.0, (640, 360))

            data = b""
            payload_size = struct.calcsize("L")

            while True:
                while len(data) < payload_size:
                    packet = client_socket.recv(2048)
                    if not packet:
                        break
                    data += packet
    
    
                packed_msg_size = data[:payload_size]
                data = data[payload_size:]
                msg_size = struct.unpack("L", packed_msg_size)[0]

                while len(data) < msg_size:
                    data += client_socket.recv(2048)

                message_size = struct.pack("L", len(data))
                connection_socket.sendall(message_size + data)
                frame_data = data[:msg_size]
                data = data[msg_size:]

                encoded_frame = pickle.loads(frame_data)
                frame = cv2.imdecode(np.frombuffer(encoded_frame, np.uint8), cv2.IMREAD_COLOR)

                # Overlay current OS time on the frame
                out.write(frame)
                current_time = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime())
                frame = cv2.putText(frame, current_time, (10, 30), cv2.FONT_HERSHEY_PLAIN, 0.7, (0, 0, 255), 2)
                cv2.imshow('Local_stream_from_global', frame)
                

                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break

            client_socket.close()
            out.release()
            cv2.destroyAllWindows()
    print("Client", client_address, "disconnected!")
    connection_socket.close()

    
server_socket.close()

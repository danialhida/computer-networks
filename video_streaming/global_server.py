import cv2
import numpy as np
import pickle
import struct
import os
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
        decoded_frame = cv2.imdecode(np.frombuffer(encoded_frame, np.uint8), cv2.IMREAD_COLOR)
        cv2.imshow("Global_stream", decoded_frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    video.release()
    cv2.destroyAllWindows()

server_socket = socket(AF_INET, SOCK_STREAM)
server_name = '127.0.0.1'
server_port = 9000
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
        video_path = message + video_extension
        send_video(connection_socket, video_path)
    elif message == "live":
        capture = cv2.VideoCapture(0)
        while True:
            result, frame = capture.read()  # Capture frame-by-frame
            if not result:
                break  # If frame capture failed, exit the loop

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
            cv2.imshow("Global_Live_Stream", frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

        # Release the capture and close the socket
        capture.release()
        cv2.destroyAllWindows()

    else:
        value = "Not found"
        connection_socket.send(value.encode())

    connection_socket.close()

server_socket.close()

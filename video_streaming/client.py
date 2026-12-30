import socket
import pickle
import struct
import cv2
import time
import numpy as np

# Server address and port
server_name = '127.0.0.1'  # Replace with the server IP address
server_port = 8000
server_address = (server_name, server_port)

# Create a TCP socket
client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client_socket.connect(server_address)

# Request a video file (without extension)
video_request = input("Enter a video name: ")
client_socket.send(video_request.encode())

data = b""
payload_size = struct.calcsize("L")

print("Received packet from cache server")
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
    if(video_request == "live"):
        cv2.imshow("Client_Live_Stream", frame)
    else:
        cv2.imshow("Client_Stream", frame)
    if cv2.waitKey(1) == 27:  # Press 'Enter' key to exit
        break

client_socket.close()
cv2.destroyAllWindows()

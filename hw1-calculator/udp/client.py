from socket import *

# Define the server address and port number
server_address = 'localhost'  # Want to access from this machine only not from internet
server_port = 10000  # Can use between 1024 to 49151 because it's a registered port

# Create the client socket
client_socket = socket(AF_INET, SOCK_DGRAM)  # UDP

# Get input from the user
exp = input("Type the expression here: ")

# Send the expression to the server
client_socket.sendto(exp.encode(), (server_address, server_port))

#Receive the answer from the server, print it, and save to the file name "result.txt"
result, server_address = client_socket.recvfrom(2048)
result = result.decode()
try:
    with open("result.txt", "w") as file:
        file.write(result)
except Exception as e:
    print("Error:", e)

# Close the socket. The process terminates
client_socket.close()

from socket import *

# Define the server name and port number
server_name = 'localhost'  # Want to access from this machine only not from internet
server_port = 10000  # Can use between 1024 to 49151 because it's a registered port

# Create the server socket
server_socket = socket(AF_INET, SOCK_DGRAM)  # UDP

# Bind the socket to our local address
server_socket.bind((server_name, server_port))
print("The server is ready to receive.")

try:
    while True:
        # Receive an expression from the client
        message, client_address = server_socket.recvfrom(2048)
        expression = message.decode()

        try:
            result = str(eval(expression))  # Evaluate the expression
        except Exception as e:
            result = "Error: " + str(e)

        # Send the result back to the client
        server_socket.sendto(result.encode(), client_address)

except KeyboardInterrupt:
    print("Press Ctrl-C to terminate while statement")
    pass

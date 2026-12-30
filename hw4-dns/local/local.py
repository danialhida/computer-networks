from socket import *

# Define the server name and port number
server_name = 'localhost'  # Want to access from this machine only not from internet
server_port = 8000  # Can use between 1024 to 49151 because it's a registered port

# Create the server socket
server_socket = socket(AF_INET, SOCK_DGRAM)  # UDP

# Bind the socket to our local address
server_socket.bind((server_name, server_port))
print("Bind succesful. Waiting for client input...")

try:
    while True:
        # Receive an expression from the client
        message, client_address = server_socket.recvfrom(2048)
        client_name , client_port = client_address
        print("Received packet from: "+client_name+":"+ str(client_port))
        urllink = message.decode()
        print("Data: "+urllink)

        try:
            with open("local_dns.txt", "r") as file:
                data_local = {}

                for line in file.readlines():
                    key, value = line.strip().split(' ')
                    data_local[key] = value 
                    
        except Exception as e:
            result = "Error: " + str(e)

        if urllink in data_local:
    # Key exists, retrieve its value
            value = data_local[urllink]
            print("Received domain: "+urllink)
            print("Sent IP address: "+value)
        else:
    # Key does not exist
            client_socket = socket(AF_INET, SOCK_STREAM)
            global_address = 'localhost'  # Want to access from this machine only not from internet
            global_port = 9000  # Can use between 1024 to 49151 because it registered port
            client_socket.connect((global_address, global_port))
            client_socket.send(urllink.encode())
            value = client_socket.recv(1024).decode()
            print("IP from global DNS: "+value)

        # Send the result back to the client
        server_socket.sendto(value.encode(), client_address)

except KeyboardInterrupt:
    print("Press Ctrl-C to terminate while statement")
    pass

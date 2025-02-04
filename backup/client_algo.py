import socket

# Client configuration
HOST = '10.42.0.1'  # The Raspberry Pi's hostname or IP address
PORT = 65432            

def main():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.connect((HOST, PORT))
        print(f"Connected to server at {HOST}:{PORT}")
        
        while True:
            demo_message = "Hi, turn right now"
            #demo_message = {r, 100, 100}
            message = input(demo_message)
            if message.lower() == 'quit':
                break
            
            s.sendall(message.encode())
            data = s.recv(1024)
            print(f"Received: {data.decode()}")

if __name__ == "__main__":
    main()
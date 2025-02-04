import socket

# Server configuration
HOST = '0.0.0.0'  # Listen on all available interfaces
PORT = 65432      # Port to listen on (non-privileged ports are > 1023)

def main():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind((HOST, PORT))
        s.listen()
        print(f"Server listening on {HOST}:{PORT}")
        
        conn, addr = s.accept()
        with conn:
            print(f"Connected by {addr}")
            while True:
                data = conn.recv(1024)
                if not data:
                    break
                command = data.decode().strip()
                print(f"Received: {command}")
                response = f"Server received command: {command}".encode()
                # Echo the received data back to the client
                conn.sendall(response)

if __name__ == "__main__":
    main()
    

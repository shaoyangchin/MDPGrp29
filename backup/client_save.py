import requests

url = 'http://10.42.0.69:5000/status'


try:
    # Sending a GET request to the /status endpoint
    response = requests.get(url)
    
    # Checking the status code of the response
    if response.status_code == 200:
        print("Server is running.")
        print("Response:", response.json())
    else:
        print(f"Error: {response.status_code} - {response.text}")
except requests.exceptions.RequestException as e:
    print(f"Failed to connect to the server: {e}")
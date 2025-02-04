import requests
from picamera2 import Picamera2
import time
import os

#FLASK_SERVER_URL = 'http://10.91.107.113:5001/'
FLASK_SERVER_URL = 'http://10.42.0.69:5000/predict'
IMAGE_FOLDER = r"/home/pi/saved_images"

# Create the folder if it doesn't exist
os.makedirs(IMAGE_FOLDER, exist_ok=True)

def capture_image(image_folder):
    """Capture an image using the Raspberry Pi Camera Module 2 and save it in the specified folder."""
    picam2 = Picamera2()
    picam2.configure(picam2.create_still_configuration())
    picam2.start()
    time.sleep(0.5)  # Camera warm-up time
    
    # Define the image file path with timestamp to ensure unique filenames
    timestamp = time.strftime("%Y%m%d_%H%M%S")
    image_path = os.path.join(image_folder, f"image_{timestamp}.jpg")
    
    picam2.capture_file(image_path)
    picam2.stop()
    
    return image_path

def send_image_to_server(image_path):
    """Send the captured image to the Flask server and receive the response."""
    with open(image_path, 'rb') as img_file:
        files = {'file': img_file}
        response = requests.post(FLASK_SERVER_URL, files=files)
        return response

def main():
    # Capture the image and get its path
    image_path = capture_image(IMAGE_FOLDER)
    
    # Send the image to the server
    response = send_image_to_server(image_path)
    
    # Check if the request was successful
    if response.status_code == 200:
        print('Image processed successfully!')
        data = response.json()
        print('Server response:', data)
        
        # Optionally, handle the received data here
        predictions = data.get('predictions', [])
        for prediction in predictions:
            print(f"Class: {prediction['class_name']}, Confidence: {prediction['confidence']:.2f}")
    else:
        print('Failed to process the image. Status code:', response.status_code)
        print('Server response:', response.text)

if __name__ == '__main__':
    main()

'''
with open(image_path, 'rb') as img:
    response = requests.post(url, files={'file': img})
    
if response.status_code == 200:
    predictions = response.json()
    for prediction in predictions:
        print(f"Detected {prediction['class_name']} with confidence {prediction['confidence']}")
        
else:
    print(f"Error: {response.status_code} - {response.text}")
'''

import os
import time
from picamera2 import Picamera2

def capture_images(file_name, image_count):
    # Create a directory for the images if it doesn't exist
    if not os.path.exists(file_name):
        os.makedirs(file_name)
        print("hi")

    # Initialize the Picamera2 object
    camera = Picamera2()

    # Configure the camera
    camera.configure(camera.create_still_configuration())

    # Start the camera
    camera.start()

    try:
        for i in range(image_count):
            # Define the file path for each image
            image_path = os.path.join('/home/pi/latest photos', f'{file_name}_{i+1}.jpg')

            print(f"Capturing image {i+1}")

            # Capture the image and save it to the specified path
            camera.capture_file(image_path)

            # Optional: Add a delay between captures
            time.sleep(0.3)


            print(f"Captured.")

    finally:
        # Ensure the camera is properly stopped
        camera.stop()

if __name__ == "__main__":
        # Get user input for the file name and number of images
        file_name = input("Enter the name for the image files: ")
        #image_count = int(input("Enter the number of images to capture: "))
        #image_count= 30
        image_count = 10
        # Call the function to capture images
        capture_images(file_name, image_count)

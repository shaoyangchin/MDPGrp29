import requests

def stitch():
    #url = 'http://10.42.0.56:5000/stitch'
    url = 'http://10.42.0.69:5000/stitch'
    #url = 'http://10.42.0.81:5001/stitch'


    try:
        # Sending a GET request to the /status endpoint
        response = requests.get(url)
        
        # Checking the status code of the response
        if response.status_code == 200:
            output_filename = '/home/pi/stitched_image.jpg'
            with open(output_filename, 'wb') as img_file:
                img_file.write(response.content)
            print(f"Stitched image received and saved as '{output_filename}'")
    except:
    # Handle errors
        print(f"Failed to get the stitched image: {response.status_code} - {response.text}")
        

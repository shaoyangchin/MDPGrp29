python3
import serial

ser = serial.Serial('/dev/ttyUSB0',115200,timeout=1)

#Write data
ser.write(b'Hello\n')

data = ser.readline()
print(data.decode('utf-8'))

ser.close()
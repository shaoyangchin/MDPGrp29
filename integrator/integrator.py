from android import AndroidBluetoothService
from stm import STMSerialService

android_bluetooth_service = AndroidBluetoothService()
android_bluetooth_service.initialize_socket()

stm_serial_service = STMSerialService()
stm_serial_service.initialize_socket()

android_receiver = android_bluetooth_service.start_receiver_process()
stm_receiver = stm_serial_service.start_receiver_process()

# sending of messages will be done exclusively only after receiving
android_receiver.join()
stm_receiver.join()




import serial
import time

arduino = serial.Serial(
    "/dev/cu.usbmodem2017_2_251",
    9600,
    timeout=1
)

time.sleep(2)

print("Connected to Arduino!")

arduino.write(b"ALLOW\n")

print("ALLOW command sent!")

time.sleep(4)

arduino.close()

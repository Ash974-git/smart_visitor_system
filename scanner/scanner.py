
import cv2
import requests
import serial
import time
import os

from pathlib import Path
from dotenv import load_dotenv

# Load the root .env file
load_dotenv(Path(__file__).resolve().parent.parent / ".env")

SCANNER_API_SECRET = os.getenv("SCANNER_API_SECRET")

if not SCANNER_API_SECRET:
    print("ERROR: SCANNER_API_SECRET is missing from .env")
    exit()

# Arduino connection
ARDUINO_PORT = "/dev/cu.usbmodem2017_2_251"

try:
    arduino = serial.Serial(ARDUINO_PORT, 9600, timeout=1)
    time.sleep(2)

    # Clear old messages from Arduino
    arduino.reset_input_buffer()

    print("Connected to Arduino!")

except serial.SerialException as e:
    print("Could not connect to Arduino:", e)
    exit()

# Open the webcam
camera = cv2.VideoCapture(0)
detector = cv2.QRCodeDetector()

if not camera.isOpened():
    print("Error: Could not access the webcam.")
    arduino.close()
    exit()

print("Entrance scanner is running!")
print("Show a QR code to the camera.")
print("Press Q to close.")

last_detected = None

try:
    while True:
        success, frame = camera.read()

        if not success:
            print("Error: Could not read from webcam.")
            break

        try:
            data, points, _ = detector.detectAndDecode(frame)
        except cv2.error:
            data, points = "", None

        if points is not None:
            points = points.astype(int).reshape(-1, 2)

            cv2.polylines(
                frame, [points], True, (0, 255, 0), 3
            )

            if data and data != last_detected:
                print("\nQR code detected!")
                last_detected = data

                try:
                    response = requests.post(
                        "https://smart-visitor-system-eta.vercel.app/scanner/verify",
                        json={"token": data},
                        headers={
                            "X-Scanner-Secret": SCANNER_API_SECRET
                        },
                        timeout=10
                    )

                    response.raise_for_status()
                    result = response.json()

                    if result.get("decision") == "ALLOW":
                        print("ACCESS ALLOWED")
                        print("Visitor:", result.get("visitor_name"))

                        arduino.reset_input_buffer()

                        arduino.write(b"ALLOW\n")
                        arduino.flush()

                        print("ALLOW command sent to Arduino!")

                        # Wait for Arduino to finish gate operation
                        start_time = time.time()

                        while time.time() - start_time < 12:
                            message = arduino.readline().decode(
                                errors="replace"
                            ).strip()

                            if message:
                                print("Arduino:", message)

                                if message == "Gate closed":
                                    break

                        else:
                            print(
                                "Warning: Arduino did not confirm gate closure."
                            )

                    else:
                        print("ACCESS DENIED")
                        print("Reason:", result.get("reason"))
                        
                        arduino.reset_input_buffer()
                        arduino.write(b"DENY\n")
                        arduino.flush()

                        print("DENY command sent to Arduino.")

                except requests.RequestException as e:
<<<<<<< Updated upstream
                    print("Backend connection or verification failed:", e)
                    print("Gate remains closed.")

>>>>>>> Stashed changes
                    print("Gate remains closed.")

                    try:
                        arduino.write(b"DENY\n")
                        arduino.flush()
                    except serial.SerialException:
                        print("Could not communicate with Arduino.")

                except (ValueError, KeyError) as e:
                    print("Invalid backend response:", e)

                    try:
                        arduino.write(b"DENY\n")
                        arduino.flush()
                    except serial.SerialException:
                        print("Could not communicate with Arduino.")

                except serial.SerialException as e:
                    print("Arduino communication failed:", e)
                    print("Gate movement could not be confirmed.")

        else:
            last_detected = None

        cv2.imshow("Entrance QR Scanner", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

finally:
    camera.release()
    cv2.destroyAllWindows()

    try:
        if arduino.is_open:
            arduino.close()
    except serial.SerialException:
        print("Arduino connection was lost during shutdown.")

    print("Scanner and Arduino connection closed.")


import cv2
import requests

# Open the webcam
camera = cv2.VideoCapture(0)
detector = cv2.QRCodeDetector()

if not camera.isOpened():
    print("Error: Could not access the webcam.")
    exit()

print("Entrance scanner is running!")
print("Show a QR code to the camera.")
print("Press Q to close.")

last_detected = None

while True:
    success, frame = camera.read()

    if not success:
        print("Error: Could not read from webcam.")
        break

    # Detect and decode QR code
    try:
        data, points, _ = detector.detectAndDecode(frame)
    except cv2.error:
        data, points = "", None

    # If a QR code is detected
    if points is not None:
        points = points.astype(int).reshape(-1, 2)

        # Draw a box around the QR code
        cv2.polylines(frame, [points], True, (0, 255, 0), 3)

        if data and data != last_detected:
            print("\nQR code detected!")
            last_detected = data

            try:
                response = requests.post(
                    "http://127.0.0.1:5000/scanner/verify",
                    json={"token": data},
                    timeout=10
                )

                result = response.json()

                if result.get("decision") == "ALLOW":
                    print("ACCESS ALLOWED")
                    print("Visitor:", result.get("visitor_name"))
                else:
                    print("ACCESS DENIED")
                    print("Reason:", result.get("reason"))

            except requests.RequestException:
                print("Could not connect to the backend.")

    else:
        last_detected = None

    # Display the camera feed
    cv2.imshow("Entrance QR Scanner", frame)

    # Press Q to close
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

# Release the camera
camera.release()
cv2.destroyAllWindows()

# Entrance QR Scanner

This directory contains the local Python application responsible for scanning and verifying visitor QR passes at the entrance of the gated residential community.

The scanner runs on the security laptop and uses its webcam to detect QR codes. It communicates with the Flask backend deployed on Vercel to verify visitor passes before sending access commands to the Arduino.

## Responsibilities

The entrance scanner performs the following operations:

1. Accesses the laptop webcam using OpenCV.
2. Detects and decodes visitor QR codes.
3. Extracts the unique token from the QR code.
4. Sends the token to the Flask verification endpoint through an HTTP POST request.
5. Authenticates scanner requests using a separate API secret.
6. Receives the verification decision from the backend.
7. Sends an `ALLOW` or `DENY` command to the Arduino through serial communication.

## Verification Process

When a QR code is detected:

- The scanner sends the extracted token to the deployed Flask backend.
- The backend verifies the token against the Supabase database.
- If the visitor pass is approved, the scanner sends `ALLOW` to the Arduino.
- If the pass is invalid, expired, revoked, or already used, the scanner sends `DENY`.
- If the backend is unreachable or verification fails, the scanner does not send an `ALLOW` command.

The scanner is designed to follow a fail-closed software approach, meaning that uncertain verification results must not authorize gate opening.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Scanner application |
| OpenCV | Webcam access and QR code detection |
| Requests | HTTP communication with the Flask backend |
| PySerial | Serial communication with Arduino |
| python-dotenv | Loading environment variables |

## Backend Communication

The scanner communicates with the Flask backend deployed on Vercel.

**Verification Endpoint:**

`https://smart-visitor-system-eta.vercel.app/scanner/verify`

The scanner sends:
- The scanned QR token in the request body.
- The scanner authentication secret through the `X-Scanner-Secret` HTTP header.

The backend returns the verification decision, which determines whether the scanner sends an access command to the Arduino.

## Arduino Communication

The scanner communicates with the Arduino Uno through a USB serial connection.

| Command | Action |
|---|---|
| `ALLOW` | Authorizes the Arduino to open the gate. |
| `DENY` | Commands the servo to remain in the closed position. |

The serial communication uses a baud rate of 9600.

When an approved pass is received, the Arduino opens the gate from 0° to 90°, holds it open for five seconds, and returns it to 0°.

## Setup and Execution

### 1. Install Dependencies

From the project root, create and activate a Python virtual environment:

```bash
python3 -m venv backend/venv
source backend/venv/bin/activate
```

Install the project dependencies:

```bash
pip install -r requirements.txt
```

### 2. Configure Environment Variables

Create a `.env` file in the project root using `.env.example` as a reference.

Set the `SCANNER_API_SECRET` to the same value configured in the deployed Flask backend.

Never commit the actual `.env` file or expose the scanner secret.

### 3. Configure the Arduino

1. Connect the Arduino Uno to the laptop using USB.
2. Upload the Arduino sketch from `arduino/gate_control.ino`.
3. Ensure the correct serial port is configured in `scanner.py`.
4. Confirm that the Arduino is communicating at 9600 baud.

### 4. Start the Scanner

From the project root, run:

```bash
python scanner/scanner.py
```

The application accesses the laptop webcam and begins detecting QR codes.

Press `Q` to close the scanner.

## Additional Files

- `scanner.py` – Main entrance QR scanning application.
- `arduino_test.py` – Separate script for testing Arduino serial communication.
- `scanner_backup.py` – Backup copy of the scanner application.

## Requirements

- Python installed on the security laptop.
- A working webcam.
- Arduino Uno connected through USB.
- Correct Arduino serial port configuration.
- Internet connectivity to reach the deployed Flask backend.
- Correct scanner authentication secret.

## Limitations

The scanner requires a locally connected laptop because it uses the laptop webcam and communicates with the Arduino through a USB serial connection.

Internet connectivity is required for communication with the cloud-hosted Flask backend and Supabase database.

The scanner is part of an academic prototype and has not been designed or tested as a production-grade residential access-control installation.

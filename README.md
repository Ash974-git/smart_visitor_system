# Smart Visitor Access Control System

A QR-based visitor access control system designed for a gated residential community. The system allows residents to register visitors and generate time-limited QR passes, which are verified at the entrance before the gate is opened.

## Project Overview

The system combines a web-based resident portal, a cloud-hosted Python Flask backend, a Supabase database, a locally running webcam-based QR scanner, and an Arduino-controlled model gate.

Residents can register visitors in advance and generate QR passes with specific validity periods. At the entrance, the QR code is scanned and verified by the backend. If approved, an access command is sent to the Arduino to operate the gate.

### How It Works

1. A resident logs into the website.
2. The resident registers a visitor and generates a time-limited QR pass.
3. The visitor presents the QR code at the entrance.
4. A webcam connected to the security laptop scans the QR code.
5. The local Python scanner sends the QR token to the Flask backend hosted on Vercel.
6. The Flask backend verifies the pass against the Supabase database.
7. If the pass is valid, the scanner sends an `ALLOW` command to the Arduino.
8. The Arduino operates the servo motor to open the model gate.
9. Invalid, expired, revoked, or previously used passes are denied.

## Technologies Used

| Component | Technology |
|---|---|
| Resident website | HTML, CSS, JavaScript |
| Website hosting | Vercel |
| Backend | Python, Flask |
| Backend hosting | Vercel |
| Database and authentication | Supabase, PostgreSQL |
| QR code generation | Python `qrcode` library |
| QR scanning | Python, OpenCV |
| Hardware controller | Arduino Uno |
| Gate mechanism | SG90 Servo Motor |
| Communication | HTTP requests and Serial communication |

## System Architecture

### Resident Access and Pass Generation

**Resident Portal (Vercel) → Flask Backend (Vercel) → Supabase Database**

The resident website communicates with the Flask backend to create, retrieve, and revoke visitor passes. Supabase handles resident authentication and stores visitor pass records.

### Entrance Verification and Gate Control

**Entrance Webcam → Local Python QR Scanner → Flask Backend (Vercel) → Supabase Database**

**Python QR Scanner → Serial Communication → Arduino Uno → Servo Motor**

The local scanner sends scanned QR tokens to the cloud-hosted backend. The backend verifies the pass and returns an access decision. The scanner then communicates the decision to the Arduino through serial communication.

## Deployment

The resident website and Flask backend are deployed on Vercel. Supabase provides cloud-based authentication and database services.

- **Resident Website:** https://smart-visitor-system-website.vercel.app
- **Flask Backend API:** https://smart-visitor-system-eta.vercel.app
- **Backend Health Check:** https://smart-visitor-system-eta.vercel.app/health

The entrance QR scanner runs locally on the security laptop because it requires access to the laptop's webcam and the Arduino's USB serial connection.

## Backend API

The project uses a Python Flask REST API deployed on Vercel. It acts as the communication layer between the resident website, Supabase database, and local entrance QR scanner.

The API handles resident profile retrieval, visitor pass creation, pass history, pass revocation, and QR pass verification.

### Main API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Checks backend availability and Supabase configuration. |
| GET | `/resident/profile` | Retrieves the authenticated resident's profile. |
| GET | `/resident/visitor_passes` | Retrieves visitor passes belonging to the authenticated resident. |
| POST | `/resident/visitor_passes` | Creates a visitor pass and generates its QR code. |
| DELETE | `/resident/visitor_passes/{pass_id}` | Revokes an active visitor pass belonging to the resident. |
| POST | `/scanner/verify` | Verifies a scanned QR token and returns an access decision. |

### API Authentication

- Resident endpoints require a valid Supabase authentication access token.
- The scanner verification endpoint requires a separate scanner authentication secret.
- The backend uses the Supabase service role key for server-side database operations.

The scanner communicates with the backend through HTTP requests, while the backend communicates with Supabase to verify visitor passes.

## QR Code Generation and Verification

When a resident registers a visitor, the Flask backend generates a unique random token using Python's `secrets` module.

The token is hashed using SHA-256, and the hash is stored in the Supabase database. The original token is used to generate the QR code through the Python `qrcode` library.

When the visitor presents the QR code:

1. The local scanner detects and decodes the QR code using OpenCV.
2. The scanner sends the token to the Flask verification endpoint.
3. The backend hashes the received token and requests verification through the Supabase database function.
4. The database checks the pass status, validity period, and previous usage.
5. The backend returns an approval or rejection decision.
6. The scanner sends the corresponding command to the Arduino.

Approved passes are marked as used during verification to prevent reuse.

## Security Features

- Resident authentication.
- Time-limited visitor passes.
- Secure random QR pass tokens.
- SHA-256 hashing of tokens before database storage.
- One-time pass verification to prevent reuse.
- Revocation of active visitor passes.
- Backend verification before granting access.
- Separate authentication secret for scanner-to-backend communication.
- Access denied when verification fails or the backend cannot be reached.

The Supabase service role key and scanner API secret are stored as environment variables and must never be exposed in the website's public code or committed to GitHub.

## Project Structure

```text
smart_visitor_system/
├── .vscode/
│   └── arduino.json
├── arduino/
│   └── gate_control.ino
├── backend/
│   ├── README.md
│   ├── app.py
│   └── requirements.txt
├── scanner/
│   ├── README.md
│   ├── arduino_test.py
│   ├── scanner.py
│   └── scanner_backup.py
├── supabase/
│   └── schema.sql
├── website/
│   ├── app.js
│   ├── index.html
│   └── styles.css
├── .env.example
├── .gitignore
├── README.md
└── requirements.txt
```

## Setup and Execution

The resident website and Flask backend are already deployed. The following instructions explain how to configure and run the local entrance scanner and hardware.

### 1. Configure Supabase

1. Create a Supabase project.
2. Open the SQL Editor.
3. Execute the SQL commands in `supabase/schema.sql`.
4. Obtain the Supabase Project URL and service role key.
5. Configure the required Supabase environment variables in the Vercel backend project.

**Never upload `.env` or expose your service role key.**

### 2. Clone the Repository

```bash
git clone https://github.com/Ash974-git/smart_visitor_system.git
cd smart_visitor_system
```

### 3. Set Up the Python Environment

Create a virtual environment:

```bash
python3 -m venv backend/venv
```

Activate it:

```bash
source backend/venv/bin/activate
```

Install the required dependencies:

```bash
pip install -r requirements.txt
```

### 4. Configure Scanner Environment Variables

Create a `.env` file in the project root using `.env.example` as a reference.

Configure the scanner API secret so it matches the secret configured in the deployed backend.

The Arduino serial port must also be correctly configured in `scanner/scanner.py`.

**Do not commit the `.env` file to GitHub.**

### 5. Connect the Hardware

1. Connect the Arduino Uno to the laptop using a USB cable.
2. Connect the SG90 servo motor to the Arduino.
3. Confirm that the serial port in the scanner configuration is correct.
4. Ensure the Arduino sketch has been uploaded and the servo is connected properly.

### 6. Start the Entrance Scanner

From the project root, activate the virtual environment if it is not already active:

```bash
source backend/venv/bin/activate
```

Run the scanner:

```bash
python scanner/scanner.py
```

The scanner uses the laptop's webcam to detect QR codes and communicates with the deployed Flask backend for verification.

**Note:** The resident website and Flask backend do not need to be started locally during normal operation because they are deployed on Vercel.

## Hardware Components

- Arduino Uno
- SG90 servo motor
- Breadboard
- Jumper wires
- USB cable
- Laptop webcam

The servo motor represents a miniature entrance barrier for demonstration purposes.

Upon receiving an approved access command, the gate opens from 0° to 90°, remains open for five seconds, and then returns to its closed position at 0°.

## Prototype Limitations

This is a university prototype demonstrating QR-based visitor verification and hardware-controlled access.

The system is designed for a single model entrance and demonstrates the integration of web technologies, cloud services, Python-based QR scanning, and microcontroller-controlled hardware.

Although the website and backend are cloud-hosted, the entrance scanner and Arduino require a locally connected laptop. Internet connectivity is required for the scanner to communicate with the deployed backend.

The prototype is not intended for direct installation in a real residential security environment. A production implementation would require additional security measures, hardware reliability testing, monitoring, and operational safeguards.

## Future Improvements

- Develop a separate resident entry authentication system.
- Extend the system to support multiple entrances.
- Integrate dedicated access-control hardware.
- Improve monitoring and error-handling mechanisms.
- Conduct additional security and reliability testing.

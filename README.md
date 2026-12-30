# Smart Visitor Access Control System

A QR-based visitor access control system designed for a gated residential community. The system allows residents to register visitors and generate time-limited QR passes, which are verified at the entrance before the gate is opened.

## Project Overview

The system combines a web-based resident portal, a cloud-hosted Python Flask backend, a Supabase database, a locally running webcam-based QR scanner, and an Arduino-controlled model gate.

Residents can register visitors in advance and generate QR passes with specific validity periods. At the entrance, the QR code is scanned and verified by the backend. If approved, an access command is sent to the Arduino to operate the gate.

### How It Works

1. A resident logs into the deployed website.
2. The resident registers a visitor and generates a time-limited QR pass.
3. The visitor presents the QR code at the entrance.
4. A webcam connected to the security laptop scans the QR code.
5. The locally running Python scanner sends the QR token to the Flask backend hosted on Vercel.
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

### Entrance Verification and Gate Control

**Entrance Webcam → Local Python QR Scanner → Flask Backend (Vercel) → Supabase Database**

**Python QR Scanner → Serial Communication → Arduino Uno → Servo Motor**

The website and Flask backend are deployed on Vercel, while the QR scanner runs locally on the security laptop. The backend handles visitor pass verification before the scanner communicates the access decision to the Arduino.

## Deployment

The resident website and Flask backend are deployed on Vercel.

- **Resident Website:** https://smart-visitor-system-website.vercel.app
- **Flask Backend API:** https://smart-visitor-system-eta.vercel.app

Supabase provides cloud-based authentication and database services.

The entrance scanner runs locally on the security laptop because it requires access to the laptop's webcam and the Arduino's USB serial connection.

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
├── arduino/
├── backend/
│   ├── app.py
│   └── README.md
├── scanner/
│   └── scanner.py
├── supabase/
│   └── schema.sql
├── website/
│   ├── index.html
│   ├── styles.css
│   └── app.js
├── .env.example
├── .gitignore
├── README.md
└── requirements.txt
```

## Setup and Execution

The website and backend are already deployed. The following instructions explain how to configure and run the local entrance scanner and hardware.

### 1. Configure Supabase

1. Create a Supabase project.
2. Open the SQL Editor.
3. Execute the SQL commands in `supabase/schema.sql`.
4. Obtain the Supabase Project URL and service role key.
5. Configure the required environment variables in the Vercel backend project.

**Never upload `.env` or expose your service role key.**

### 2. Configure the Local Environment

Clone the repository:

```bash
git clone https://github.com/Ash974-git/smart_visitor_system.git
cd smart_visitor_system
```

Create and activate a Python virtual environment:

```bash
python3 -m venv backend/venv
source backend/venv/bin/activate
```

Install the required dependencies:

```bash
pip install -r requirements.txt
```

### 3. Configure Scanner Environment Variables

Create a `.env` file in the project root using `.env.example` as a reference.

Configure the scanner API secret so it matches the secret configured in the deployed backend.

The scanner also needs the correct Arduino serial port configured in `scanner/scanner.py`.

### 4. Connect the Hardware

1. Connect the Arduino Uno to the laptop using a USB cable.
2. Connect the SG90 servo motor to the Arduino.
3. Confirm that the serial port in the scanner configuration is correct.
4. Ensure the Arduino sketch is uploaded and the servo is connected properly.

### 5. Start the Entrance Scanner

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

The servo motor represents a miniature entrance barrier for demonstration purposes. Upon receiving an approved access command, the gate opens from 0° to 90°, remains open for five seconds, and then returns to its closed position.

## Prototype Limitations

This is a university prototype demonstrating QR-based visitor verification and hardware-controlled access.

The system is designed for a single model entrance and demonstrates the integration of web technologies, cloud services, Python-based QR scanning, and microcontroller-controlled hardware.

Although the website and backend are cloud-hosted, the entrance scanner and Arduino require a locally connected laptop. Internet connectivity is required for the scanner to communicate with the deployed backend.

A production implementation would require additional security measures, hardware reliability testing, monitoring, and operational safeguards before deployment in an actual residential community.

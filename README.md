# Smart Visitor Access Control System

A QR-based visitor access control system designed for a gated residential community. The system allows residents to register visitors and generate time-limited QR passes, which are verified at the entrance before the gate is opened.

## Project Overview

The system combines a resident web portal, a Python backend, a Supabase database, a webcam-based QR scanner, and an Arduino-controlled model gate.

### How It Works

1. A resident logs into the website.
2. The resident registers a visitor and generates a time-limited QR pass.
3. The visitor presents the QR code at the entrance.
4. A webcam connected to the security computer scans the QR code.
5. The Flask backend verifies the pass against the Supabase database.
6. If the pass is valid, the backend authorizes the Arduino to open the model gate.
7. Invalid, expired, revoked, or previously used passes are denied.

## Technologies Used

| Component | Technology |
|---|---|
| Resident website | HTML, CSS, JavaScript |
| Backend | Python, Flask |
| Database and authentication | Supabase, PostgreSQL |
| QR code generation | Python QR Code |
| QR scanning | Python, OpenCV |
| Hardware controller | Arduino Uno |
| Gate mechanism | SG90 Servo Motor |
| Communication | HTTP requests and Serial communication |

## System Architecture

**Resident Portal → Flask Backend → Supabase Database**

**Entrance Webcam → Python QR Scanner → Flask Backend → Arduino Uno → Servo Motor**

The backend handles pass verification before sending an access command to the Arduino.

## Security Features

- Time-limited visitor passes.
- Resident authentication.
- Random QR pass tokens.
- SHA-256 hashing of tokens before database storage.
- One-time pass verification to prevent reuse.
- Revocation of visitor passes.
- Access denied when verification fails or the backend cannot be reached.

The Supabase service role key is kept in the local `.env` file and is not included in the website code or GitHub repository.

## Project Structure

```text
smart_visitor_system/
├── arduino/
├── backend/
│   ├── app.py
│   └── README.md
├── scanner/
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

## Local Setup

### 1. Configure Supabase

1. Create a Supabase project.
2. Open the SQL Editor.
3. Run the SQL commands in `supabase/schema.sql`.
4. Obtain the Project URL and service role key from your Supabase project settings.
5. Copy `.env.example` to `.env` and enter your credentials.

**Never upload `.env` or expose your service role key.**

### 2. Install Python Dependencies

From the project root, run:

```bash
python3 -m venv backend/venv
source backend/venv/bin/activate
pip install -r requirements.txt
```

### 3. Start the Backend

```bash
cd backend
python app.py
```

The Flask backend runs locally on port 5000.

### 4. Open the Resident Website

Open `website/index.html` using VS Code Live Server.

### 5. Start the Entrance Scanner

From the project root, activate the virtual environment if necessary and run:

```bash
source backend/venv/bin/activate
python scanner/scanner.py
```

Connect the Arduino and ensure its serial port is correctly configured in the scanner.

## Hardware Components

- Arduino Uno
- SG90 servo motor
- Breadboard
- Jumper wires
- USB cable
- Computer webcam

The servo represents a miniature entrance barrier for demonstration purposes.

## Prototype Limitations

This is a university prototype demonstrating QR-based visitor verification and hardware-controlled access.

The backend and scanner run locally on the security computer, while Supabase provides the database and authentication services. Internet access is therefore required for communication with the Supabase project.

The prototype is designed for a model gate, not a real residential security installation. A production system would require additional security, reliability, monitoring, and operational testing.

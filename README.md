# Smart Visitor Access System

Starter structure for a university prototype:
- Resident website: HTML/CSS/JavaScript
- Backend: Python + Flask
- Database/authentication: Supabase (PostgreSQL + Supabase Auth)
- Entrance scanner: Python + webcam
- Gate controller: Arduino Uno + SG90 servo

## Project structure

```text
smart_visitor_system/
├── README.md
├── .gitignore
├── .env.example
├── requirements.txt
├── supabase/
│   └── schema.sql
├── backend/
│   ├── app.py
│   └── README.md
├── website/
│   ├── index.html
│   ├── styles.css
│   └── app.js
├── scanner/
│   └── README.md
└── arduino/
    └── gate_control.ino
```

## 1. Create the Supabase project

1. Create a project at https://supabase.com/
2. Open **SQL Editor** in your Supabase dashboard.
3. Open `supabase/schema.sql`, copy its contents, paste into SQL Editor, and run it.
4. In **Project Settings → API**, copy the Project URL and `service_role` key.
5. Put those values in your local `.env` file (make a copy of `.env.example`).

**Never put the service role key in website JavaScript or commit it to GitHub.**

## 2. Install Python dependencies

From this project folder, create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and fill in the Supabase values.

## 3. Run the starter backend

```bash
python backend/app.py
```

Then visit http://127.0.0.1:5000/health

The current backend is a foundation, not the finished deployed system. The next development stage is to connect the resident website to Supabase Auth and add the visitor registration/QR screens.

## Database design

There is **one Supabase database** with two application tables:

- `profiles`: resident profile linked to Supabase Auth.
- `visitor_passes`: each visitor pass, its owner, validity window, status, and one-time-use timestamp.

Supabase Auth manages passwords; passwords are not stored in the `profiles` table.

The QR code should contain a random opaque pass token, not the visitor's name or address. The database stores only a SHA-256 hash of that token. The entrance scanner sends the scanned token to the trusted Flask backend for verification.

## Prototype limitations

- The database schema is ready to apply, but website login and pass-generation screens are the next implementation step.
- The backend starter exposes a health endpoint only at this stage.
- Do not connect the servo to a real security gate. Demonstrate with a small model and keep the mechanism safe.
- For a production access system, add stronger operational controls, audit logging, backup, rate limiting, and a secure deployment review.

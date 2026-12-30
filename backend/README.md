# Flask Backend

This directory contains the Flask backend for the Smart Visitor Access Control System.

The backend is deployed on **Vercel** and acts as the communication layer between the resident website, Supabase database, and local entrance QR scanner.

## Responsibilities

The Flask backend handles:

1. Resident authentication by validating Supabase Auth access tokens.
2. Retrieval of authenticated resident profiles.
3. Creation of visitor passes with specified validity periods.
4. Generation of cryptographically secure QR tokens.
5. Storage of SHA-256 token hashes in the Supabase database.
6. Retrieval and revocation of resident-owned visitor passes.
7. QR token verification through the `consume_visitor_pass` Supabase database function.
8. Returning `ALLOW` or `DENY` decisions to the local entrance scanner.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Checks backend availability and Supabase configuration. |
| GET | `/resident/profile` | Retrieves the authenticated resident's profile. |
| GET | `/resident/visitor_passes` | Retrieves visitor passes belonging to the authenticated resident. |
| POST | `/resident/visitor_passes` | Creates a visitor pass and generates its QR code. |
| DELETE | `/resident/visitor_passes/{pass_id}` | Revokes an active visitor pass belonging to the authenticated resident. |
| POST | `/scanner/verify` | Verifies a scanned QR token and returns an access decision. |

## Authentication and Security

### Resident Authentication

Resident endpoints require a valid Supabase Auth access token, provided through the HTTP Authorization header:

```http
Authorization: Bearer <access_token>
```

The backend validates the token before allowing access to resident-specific operations.

### QR Token Security

- A unique token is generated using Python's `secrets` module.
- The token is hashed using SHA-256.
- Only the hash is stored in the `visitor_passes` database table.
- The original token is included in the generated QR code.

### Scanner Authentication

The scanner verification endpoint requires a separate secret provided through the `X-Scanner-Secret` HTTP header.

The backend checks this secret before processing verification requests.

### Visitor Pass Verification

The `/scanner/verify` endpoint calls the Supabase `consume_visitor_pass` database function.

The function checks:

- Whether the token exists.
- Whether the visitor pass is active.
- Whether the current time falls within the permitted validity period.
- Whether the pass has already been used.

Approved passes are marked as used to prevent reuse.

The backend returns an `ALLOW` decision for approved passes and a `DENY` decision for rejected or unsuccessful verification.

## Deployment

The Flask backend is deployed on Vercel.

**Backend Base URL:**

https://smart-visitor-system-eta.vercel.app

**Health Check:**

https://smart-visitor-system-eta.vercel.app/health

The backend connects to Supabase using environment variables configured in the Vercel project settings.

## Environment Variables

The backend requires the following environment variables:

| Variable | Purpose |
|---|---|
| `SUPABASE_URL` | Supabase project URL. |
| `SUPABASE_SERVICE_ROLE_KEY` | Server-side Supabase service-role key. |
| `SCANNER_API_SECRET` | Secret used to authenticate the local scanner. |

These variables must be configured securely in the Vercel project settings.

**Never expose the Supabase service-role key or scanner API secret in frontend code or commit them to GitHub.**

## Local Development

The backend can also be run locally for development and testing.

Install the project dependencies from the root directory:

```bash
pip install -r requirements.txt
```

Configure the required environment variables in the root `.env` file, then run:

```bash
cd backend
python app.py
```

The local Flask server runs on port `5000` by default.

Debug mode is disabled by default.

**Note:** Local execution is optional. The deployed website and entrance scanner communicate with the Flask backend hosted on Vercel during normal operation.

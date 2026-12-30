
import os
import secrets
import hashlib
import base64
import io

from pathlib import Path
from functools import wraps
from datetime import date, datetime

from flask import Flask, jsonify, request
from flask_cors import CORS
from dotenv import load_dotenv
from supabase import create_client
import qrcode
import hmac

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

app = Flask(__name__)
CORS(app, resources={
    r"/*": {
        "origins": [
            "https://smart-visitor-system-website.vercel.app",
            "https://smart-visitor-system.netlify.app",
            "http://127.0.0.1:5500",
            "http://localhost:5500"
        ]
    }
})

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_SERVICE_ROLE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY")
SCANNER_API_SECRET = os.getenv("SCANNER_API_SECRET")

supabase = None

if SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY:
    supabase = create_client(SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY)


# Authenticate residents
def require_resident(function):
    @wraps(function)
    def wrapper(*args, **kwargs):

        if supabase is None:
            return jsonify({"error": "Supabase is not configured"}), 500

        auth_header = request.headers.get("Authorization", "")

        if not auth_header.startswith("Bearer "):
            return jsonify({"error": "Authentication token missing"}), 401

        token = auth_header.split(" ", 1)[1]

        try:
            user_response = supabase.auth.get_user(token)
            resident = user_response.user

            if resident is None:
                return jsonify({"error": "Invalid authentication token"}), 401

            request.resident = resident

        except Exception:
            return jsonify({"error": "Invalid or expired token"}), 401

        return function(*args, **kwargs)

    return wrapper


# Health check
@app.get("/health")
def health():
    return jsonify({
        "status": "ok",
        "supabase_configured": supabase is not None,
        "message": "Smart Visitor System backend is running."
    })



# Get resident profile
@app.get("/resident/profile")
@require_resident
def resident_profile():

    try:
        result = (
            supabase.table("profiles")
            .select("full_name, resident_code, role")
            .eq("id", str(request.resident.id))
            .limit(1)
            .execute()
        )

        if not result.data:
            return jsonify({
                "error": "Resident profile not found"
            }), 404

        profile = result.data[0]

        return jsonify({
            "authenticated": True,
            "resident_id": str(request.resident.id),
            "resident_name": profile["full_name"],
            "resident_code": profile["resident_code"],
            "role": profile["role"],
            "email": request.resident.email
        }), 200

    except Exception:
        app.logger.exception("Resident profile retrieval failed")
        return jsonify({
            "error": "Could not retrieve resident profile"
        }), 500


# Get visitor passes belonging to the logged-in resident
@app.get("/resident/visitor_passes")
@require_resident
def get_visitor_passes():

    try:
        result = (
            supabase.table("visitor_passes")
            .select(
                "id, visitor_name, visit_date, valid_from, "
                "valid_until, status, used_at, created_at"
            )
            .eq("resident_id", str(request.resident.id))
            .order("created_at", desc=True)
            .execute()
        )

        return jsonify({
            "visitor_passes": result.data
        }), 200

    except Exception:
        app.logger.exception("Could not retrieve visitor passes")
        return jsonify({
            "error": "Could not retrieve visitor passes"
        }), 500


# Create a visitor pass
@app.post("/resident/visitor_passes")
@require_resident
def create_visitor_pass():

    data = request.get_json(silent=True) or {}

    visitor_name = data.get("visitor_name")
    visit_date = data.get("visit_date")
    valid_from = data.get("valid_from")
    valid_until = data.get("valid_until")

    if not all([visitor_name, visit_date, valid_from, valid_until]):
        return jsonify({"error": "All visitor details are required"}), 400

    if not isinstance(visitor_name, str) or not visitor_name.strip():
        return jsonify({"error": "Invalid visitor name"}), 400

    try:
        date.fromisoformat(visit_date)

        start_time = datetime.fromisoformat(valid_from.replace("Z", "+00:00"))
        end_time = datetime.fromisoformat(valid_until.replace("Z", "+00:00"))

        if start_time.tzinfo is None or end_time.tzinfo is None:
            raise ValueError("Timezone information is required")

        if end_time <= start_time:
            return jsonify({"error": "Expiry must be after start time"}), 400

    except (ValueError, TypeError):
        return jsonify({"error": "Invalid date or time format"}), 400

    # Generate a secure random QR token
    qr_token = secrets.token_urlsafe(32)

    # Store only the SHA-256 hash
    token_hash = hashlib.sha256(qr_token.encode()).hexdigest()

    # Generate the QR-code image
    qr_image = qrcode.make(qr_token)

    image_buffer = io.BytesIO()
    qr_image.save(image_buffer, format="PNG")

    qr_base64 = base64.b64encode(image_buffer.getvalue()).decode("utf-8")

    try:
        result=supabase.table("visitor_passes").insert({
            "resident_id": str(request.resident.id),
            "visitor_name": visitor_name.strip(),
            "visit_date": visit_date,
            "valid_from": valid_from,
            "valid_until": valid_until,
            "token_hash": token_hash,
            "status": "active"
        }).execute()

        if not result.data:
            return jsonify({"error": "Could not create visitor pass"}), 500

        return jsonify({
            "message": "Visitor pass created successfully",
            "visitor_pass": result.data[0],
            "qr_code": "data:image/png;base64," + qr_base64
        }), 201

    except Exception:
        app.logger.exception("Visitor pass creation failed")
        return jsonify({"error": "Could not create visitor pass"}), 500


# Revoke a visitor pass
@app.delete("/resident/visitor_passes/<pass_id>")
@require_resident
def revoke_visitor_pass(pass_id):

    try:
        result = (
            supabase.table("visitor_passes")
            .update({"status": "revoked"})
            .eq("id", pass_id)
            .eq("resident_id", str(request.resident.id))
            .eq("status", "active")
            .execute()
        )

        if not result.data:
            return jsonify({
                "error": "Pass not found, already revoked, or not owned by you"
            }), 404

        return jsonify({
            "message": "Visitor pass revoked successfully"
        }), 200


    except Exception:
        app.logger.exception("Visitor pass revocation failed")
        return jsonify({"error": "Could not revoke visitor pass"}), 500

# Verify a visitor's QR code
@app.post("/scanner/verify")
def verify_visitor_pass():

    if not SCANNER_API_SECRET:
        return jsonify({"error": "Scanner authentication is not configured"}), 503

    scanner_secret = request.headers.get("X-Scanner-Secret", "")

    if not hmac.compare_digest(scanner_secret, SCANNER_API_SECRET):
        return jsonify({"error": "Unauthorized scanner"}), 401

    if supabase is None:
        return jsonify({"error": "Supabase is not configured"}), 500

    data = request.get_json(silent=True) or {}
    qr_token = data.get("token")

    if not isinstance(qr_token, str) or not qr_token.strip():
        return jsonify({
            "decision": "DENY",
            "reason": "missing_token"
        }), 400

    token_hash = hashlib.sha256(qr_token.encode()).hexdigest()

    try:
        result = supabase.rpc(
            "consume_visitor_pass",
            {"p_token_hash": token_hash}
        ).execute()

        if not result.data:
            return jsonify({
                "decision": "DENY",
                "reason": "invalid"
            }), 200

        pass_result = result.data[0]
        outcome = pass_result["outcome"]

        if outcome == "approved":
            return jsonify({
                "decision": "ALLOW",
                "visitor_name": pass_result["visitor_name"],
                "resident_id": pass_result["resident_id"]
            }), 200

        return jsonify({
            "decision": "DENY",
            "reason": outcome
        }), 200

    except Exception:
        app.logger.exception("QR verification failed")
        return jsonify({
            "decision": "DENY",
            "reason": "verification_error"
        }), 500

    # Hash the scanned QR token
    token_hash = hashlib.sha256(qr_token.encode()).hexdigest()

    try:
        result = supabase.rpc(
            "consume_visitor_pass",
            {"p_token_hash": token_hash}
        ).execute()

        if not result.data:
            return jsonify({
                "decision": "DENY",
                "reason": "invalid"
            }), 200

        pass_result = result.data[0]
        outcome = pass_result["outcome"]

        if outcome == "approved":
            return jsonify({
                "decision": "ALLOW",
                "visitor_name": pass_result["visitor_name"],
                "resident_id": pass_result["resident_id"]
            }), 200

        return jsonify({
            "decision": "DENY",
            "reason": outcome
        }), 200

    except Exception:
        app.logger.exception("QR verification failed")
        return jsonify({
            "decision": "DENY",
            "reason": "verification_error"
        }), 500

if __name__ == "__main__":
    host = os.getenv("FLASK_HOST", "127.0.0.1")
    port = int(os.getenv("FLASK_PORT", "5000"))
    app.run(host=host, port=port, debug=False)
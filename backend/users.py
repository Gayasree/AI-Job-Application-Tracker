from flask import Blueprint, request, jsonify, current_app
from marshmallow import ValidationError
from models import RegisterSchema, UserOutSchema
from database import db
from auth import hash_password, create_access_token, verify_password, decode_access_token
import uuid
from datetime import datetime, timezone

users_bp = Blueprint("users", __name__)

register_schema = RegisterSchema()
user_out_schema = UserOutSchema()


# Enable CORS for all /users routes
@users_bp.after_request
def after_request(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization"
    return response


# ---------------- REGISTER ----------------
@users_bp.route("/register", methods=["POST"])
def register():
    try:
        payload = request.get_json(force=True)
        if isinstance(payload.get("skills"), str):
            payload["skills"] = [s.strip() for s in payload["skills"].split(",") if s.strip()]
        loaded = register_schema.load(payload)
    except ValidationError as err:
        return jsonify({"errors": err.messages}), 400
    except Exception:
        current_app.logger.exception("register_payload_error")
        return jsonify({"detail": "Invalid request body"}), 400

    email_value = loaded["email"].strip().lower()
    try:
        if db.users.find_one({"email": email_value}):
            return jsonify({"detail": "Email already registered"}), 400
    except Exception as e:
        current_app.logger.error(f"Database error during registration: {e}")
        return jsonify({"detail": "Registration failed"}), 500

    hashed = hash_password(loaded["password"])
    dob_value = loaded["dob"].isoformat() if hasattr(loaded["dob"], "isoformat") else str(loaded["dob"])

    user_doc = {
        "_id": str(uuid.uuid4()),
        "name": loaded["name"],
        "email": email_value,
        "password": hashed,
        "dob": dob_value,
        "age": int(loaded["age"]),
        "skills": loaded["skills"],
        "role": loaded["role"],
        "created_at": datetime.now(timezone.utc).isoformat()
    }

    try:
        db.users.insert_one(user_doc)
    except Exception as e:
        current_app.logger.error(f"Database error inserting user: {e}")
        return jsonify({"detail": "Registration failed"}), 500

    response_payload = {
        "id": user_doc["_id"],
        "name": user_doc["name"],
        "email": user_doc["email"],
        "dob": dob_value,
        "age": user_doc["age"],
        "skills": user_doc["skills"],
        "role": user_doc["role"]
    }

    return jsonify(user_out_schema.dump(response_payload)), 201


# ---------------- LOGIN ----------------
@users_bp.route("/login", methods=["POST"])
def login():
    try:
        payload = request.get_json(force=True)
        email = payload.get("email", "").strip().lower()
        password = payload.get("password", "")
    except Exception:
        return jsonify({"detail": "Invalid JSON payload"}), 400

    if not email or not password:
        return jsonify({"detail": "Email and password are required"}), 400

    # Prevent NoSQL injection by ensuring email is a string
    if not isinstance(email, str) or len(email) > 254:
        return jsonify({"detail": "Invalid email format"}), 400
    
    try:
        user = db.users.find_one({"email": email})
    except Exception as e:
        current_app.logger.error(f"Database error during login: {e}")
        return jsonify({"detail": "Login failed"}), 500
    if not user or not verify_password(password, user.get("password", "")):
        return jsonify({"detail": "Incorrect username or password"}), 401

    try:
        token = create_access_token({"sub": user["email"]})
    except Exception:
        current_app.logger.exception("login_token_error")
        return jsonify({"detail": "Token creation failed"}), 500

    if isinstance(token, bytes):
        token = token.decode()

    return jsonify({"access_token": token, "token_type": "bearer"}), 200


# ---------------- PROFILE ----------------
@users_bp.route("/me", methods=["GET"])
def get_profile():
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        return jsonify({"detail": "Missing or invalid Authorization header"}), 401

    token = auth_header.split(" ")[1]
    payload = decode_access_token(token)
    if not payload:
        return jsonify({"detail": "Invalid or expired token"}), 401

    user = db.users.find_one({"email": payload["sub"]})
    if not user:
        return jsonify({"detail": "User not found"}), 404

    user.pop("password", None)
    return jsonify({
        "id": user["_id"],
        "name": user["name"],
        "email": user["email"],
        "role": user["role"],
        "age": user["age"],
        "dob": user["dob"],
        "skills": user["skills"]
    }), 200

from flask import Blueprint, request, jsonify
from database import db
from auth import decode_access_token
from bson import ObjectId
from bson.errors import InvalidId

admin_bp = Blueprint("admin_bp", __name__)

def get_current_user():
    """Get current user from JWT token"""
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        return None
    
    token = auth_header.split(" ")[1]
    payload = decode_access_token(token)
    if not payload:
        return None
    
    user = db.users.find_one({"email": payload["sub"]})
    return user

def admin_required():
    current_user = get_current_user()
    if not current_user or current_user.get("role") != "Admin":
        return False, jsonify({"error": "Admin access required"}), 403
    return True, None, None

# ---------------------------- Add a Company ----------------------------
@admin_bp.route("/add_company", methods=["POST"])
def add_company():
    allowed, err_response, status = admin_required()
    if not allowed:
        return err_response, status

    data = request.json
    if not data or not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON data"}), 400
    
    name = data.get("name")
    app_link = data.get("application_link")
    
    if not name or not isinstance(name, str) or not app_link or not isinstance(app_link, str):
        return jsonify({"error": "Company name and application link are required as strings"}), 400

    try:
        if db.companies.find_one({"name": name}):
            return jsonify({"message": "Company already exists"}), 409
        
        # Sanitize data before insertion
        clean_data = {
            "name": str(name).strip(),
            "application_link": str(app_link).strip(),
            "description": str(data.get("description", "")).strip() if data.get("description") else ""
        }
        
        db.companies.insert_one(clean_data)
    except Exception as e:
        return jsonify({"error": "Database operation failed"}), 500
    return jsonify({"message": "Company added successfully"}), 201

@admin_bp.route("/users", methods=["GET"])
def get_registered_users():
    allowed, err_response, status = admin_required()
    if not allowed:
        return err_response, status

    all_users = []
    for user in db.users.find():
        all_users.append({
            "id": user.get("_id"),
            "name": user.get("name"),
            "email": user.get("email"),
            "role": user.get("role"),
            "age": user.get("age"),
            "dob": user.get("dob"),
            "skills": user.get("skills", [])
        })

    return jsonify(all_users), 200

@admin_bp.route("/applications", methods=["GET"])
def get_user_applications():
    allowed, err_response, status = admin_required()
    if not allowed:
        return err_response, status

    applications = list(db.applications.find())
    user_ids = {app.get("user_id") for app in applications if app.get("user_id")}
    users_map = {}
    if user_ids:
        for user in db.users.find({"_id": {"$in": list(user_ids)}}):
            users_map[user.get("_id")] = {
                "name": user.get("name"),
                "email": user.get("email"),
                "role": user.get("role"),
            }

    response_payload = []
    for app_data in applications:
        user_id = app_data.get("user_id")
        associated_user = users_map.get(user_id, {})
        response_payload.append({
            "id": str(app_data.get("_id")),
            "user_id": user_id,
            "user_name": app_data.get("applicant_name"),
            "user_email": app_data.get("email"),
            "user_role": associated_user.get("role"),
            "company": app_data.get("company"),
            "role": app_data.get("role"),
            "status": app_data.get("status"),
            "applied_date": app_data.get("applied_date"),
            "rounds": app_data.get("rounds", []),
            "created_at": app_data.get("created_at"),
            "updated_at": app_data.get("updated_at"),
        })

    return jsonify(response_payload), 200

# ---------------------------- Update a Company ----------------------------
@admin_bp.route("/update_company", methods=["PUT"])
def update_company():
    allowed, err_response, status = admin_required()
    if not allowed:
        return err_response, status

    data = request.json
    if not data or not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON data"}), 400
    
    name = data.get("name")
    if not name or not isinstance(name, str):
        return jsonify({"error": "Company name is required as string"}), 400

    try:
        # Remove system fields
        data.pop("_id", None)
        data.pop("id", None)
        
        # Sanitize update data
        clean_data = {}
        for key, value in data.items():
            if key in ["name", "application_link", "description"] and isinstance(value, str):
                clean_data[key] = str(value).strip()

        existing = db.companies.find_one({"name": name})
        if not existing:
            return jsonify({"message": "Company not found"}), 404

        db.companies.update_one({"name": name}, {"$set": clean_data})
    except Exception as e:
        return jsonify({"error": "Database operation failed"}), 500
    updated = db.companies.find_one({"name": data["name"]})
    updated["id"] = str(updated["_id"])
    updated.pop("_id", None)
    return jsonify(updated), 200

# ---------------------------- Delete a Company ----------------------------
@admin_bp.route("/delete_company", methods=["DELETE"])
def delete_company():
    allowed, err_response, status = admin_required()
    if not allowed:
        return err_response, status

    data = request.json
    if not data or not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON data"}), 400
    
    name = data.get("name")
    if not name or not isinstance(name, str):
        return jsonify({"error": "Company name is required as string"}), 400

    try:
        existing = db.companies.find_one({"name": name})
        if not existing:
            return jsonify({"message": "Company not found"}), 404

        db.companies.delete_one({"name": name})
    except Exception as e:
        return jsonify({"error": "Database operation failed"}), 500
    return jsonify({"message": "Company deleted successfully"}), 200

# ---------------------------- Get All Companies ----------------------------
@admin_bp.route("/get_companies", methods=["GET"])
def get_companies():
    allowed, err_response, status = admin_required()
    if not allowed:
        return err_response, status

    all_companies = []
    for c in db.companies.find():
        c["id"] = str(c["_id"])
        c.pop("_id")
        all_companies.append(c)

    return jsonify(all_companies), 200

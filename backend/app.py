from flask import Flask, jsonify, request
from flask_cors import CORS
import os
from dotenv import load_dotenv

load_dotenv()

# Import blueprints
from users import users_bp
from routes.company_routes import companies_bp
from routes.skills_analyser import company_predictor_bp
from admin import admin_bp
from applications import applications_bp
from database import db, DB_NAME, client
from quiz.quiz_App import quiz_bp

# Try to import email blueprint (optional)
try:
    from routes.email_routes import email_bp
    EMAIL_ROUTES_AVAILABLE = True
except ImportError as e:
    print(f"⚠️  Email routes not available: {e}")
    EMAIL_ROUTES_AVAILABLE = False

# -----------------------------
# Initialize Flask App
# -----------------------------
app = Flask(__name__)

# -----------------------------
# Enable CORS
# -----------------------------
CORS(app, resources={
    r"/*": {
        "origins": [
            "http://localhost:3000",
            "http://127.0.0.1:3000",
            "http://localhost:3001",
            "http://127.0.0.1:3001"
        ],
        "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        "allow_headers": ["Content-Type", "Authorization", "Accept"],
        "supports_credentials": True
    }
})

# Add preflight handling
@app.before_request
def handle_preflight():
    if request.method == "OPTIONS":
        response = jsonify({})
        response.headers.add("Access-Control-Allow-Origin", "*")
        response.headers.add('Access-Control-Allow-Headers', "*")
        response.headers.add('Access-Control-Allow-Methods', "*")
        return response

# -----------------------------
# Register Blueprints
# -----------------------------
app.register_blueprint(users_bp, url_prefix="/users")
app.register_blueprint(companies_bp, url_prefix="/companies")
app.register_blueprint(company_predictor_bp, url_prefix="/predict")
app.register_blueprint(admin_bp, url_prefix="/admin")
app.register_blueprint(quiz_bp, url_prefix="/quiz")
app.register_blueprint(applications_bp, url_prefix="/applications")

# Register email blueprint if available
if EMAIL_ROUTES_AVAILABLE:
    app.register_blueprint(email_bp, url_prefix="/email")

# -----------------------------
# Root Route
# -----------------------------
@app.route("/")
def home():
    return jsonify({
        "message": "✅ Job Application Tracker API with Gemini Quiz is running!",
        "client": request.headers.get("User-Agent"),
        "origin": request.headers.get("Origin", "No origin detected")
    }), 200

# -----------------------------
# Database Status Route
# -----------------------------
@app.route("/db-status")
def db_status():
    try:
        client.admin.command("ping")
        collections = db.list_collection_names()
        return jsonify({
            "status": "connected",
            "database": DB_NAME,
            "message": "MongoDB connection is active ✅",
            "collections": [
                {"name": coll, "documents": db[coll].count_documents({})}
                for coll in collections
            ]
        }), 200
    except Exception as e:
        print(f"❌ Database error: {str(e)}")
        return jsonify({
            "status": "error",
            "message": "Database connection failed"
        }), 500

# -----------------------------
# Run Flask App
# -----------------------------
if __name__ == "__main__":
    print("\n" + "="*50)
    print("🚀 Starting AI Job Tracker Backend Server")
    print("="*50)
    print(f"📍 Server URL: http://127.0.0.1:8000")
    print(f"🌐 CORS enabled for frontend on port 3000")
    print(f"📊 Database: {DB_NAME}")
    print("="*50 + "\n")
    
    app.run(debug=True, host="127.0.0.1", port=8000)

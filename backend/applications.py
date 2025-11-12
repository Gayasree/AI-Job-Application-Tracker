from flask import Blueprint, request, jsonify
from database import db
from datetime import datetime, timezone
import uuid
import pandas as pd
import os
import traceback
from routes.email_service import EmailService

applications_bp = Blueprint("applications", __name__)
email_service = EmailService()

# CSV File Path - Use absolute path
CSV_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "applications.csv")

# Initialize CSV file if not exists
print(f"📁 CSV file path: {CSV_FILE}")
if not os.path.exists(CSV_FILE):
    try:
        df = pd.DataFrame(columns=["Application ID", "User ID", "Applicant Name", "Company", "Role", "Email", "Applied Date", "Interview Rounds", "Status", "Created At"])
        df.to_csv(CSV_FILE, index=False)
        print(f"✅ Created new CSV file: {CSV_FILE}")
    except Exception as e:
        print(f"❌ Failed to create CSV file: {e}")
else:
    print(f"✅ CSV file already exists: {CSV_FILE}")

# Mock current_user function (replace with your auth implementation)
def get_current_user():
    payload = request.get_json(silent=True) or {}
    return {"_id": payload.get("user_id")}


@applications_bp.route("/apply", methods=["POST", "OPTIONS"])
def apply():
    if request.method == "OPTIONS":
        return "", 204
    try:
        print("\n" + "="*60)
        print("📝 Application Submission Request")
        print("="*60)
        
        # Validate request data
        data = request.get_json(silent=True)
        if not data:
            return jsonify({"error": "Request body must be JSON"}), 400
        
        # Required fields
        required_fields = ["user_id", "applicant_name", "company", "role", "email", "rounds", "applied_date"]
        missing_fields = [field for field in required_fields if field not in data]
        if missing_fields:
            return jsonify({"error": f"Missing required fields: {', '.join(missing_fields)}"}), 400
        
        current_user = get_current_user()
        user_id = str(data.get("user_id") or current_user.get("_id")).strip()
        if not user_id:
            return jsonify({"error": "user_id is required"}), 400

        applicant_name = str(data.get("applicant_name", "")).strip()
        company = str(data.get("company", "")).strip()
        role = str(data.get("role", "")).strip()
        email_value = str(data.get("email", "")).strip()
        applied_date_str = str(data.get("applied_date", "")).strip()

        if not all([applicant_name, company, role, email_value, applied_date_str]):
            return jsonify({"error": "All fields are required"}), 400

        # Validate rounds
        rounds_input = data.get("rounds", [])
        if not isinstance(rounds_input, list):
            return jsonify({"error": "Rounds must be a list"}), 400

        sanitized_rounds = []
        for round_entry in rounds_input:
            if not isinstance(round_entry, dict):
                continue
            name_value = str(round_entry.get("name", "")).strip()
            date_value = round_entry.get("date") or round_entry.get("round_date")
            if not name_value or not date_value:
                continue
            try:
                parsed_date = datetime.fromisoformat(str(date_value).replace('Z', '+00:00'))
            except ValueError:
                continue
            sanitized_rounds.append({
                "name": name_value,
                "date": parsed_date.isoformat(),
                "company": company,
                "email": email_value
            })
        if not sanitized_rounds:
            return jsonify({"error": "At least one valid round is required"}), 400

        # Prepare application document
        now_iso = datetime.now(timezone.utc).isoformat()
        application_id = str(uuid.uuid4())
        status_value = str(data.get("status", "applied")).strip() or "applied"

        application_doc = {
            "_id": application_id,
            "user_id": user_id,
            "applicant_name": applicant_name,
            "company": company,
            "email": email_value,
            "rounds": sanitized_rounds,
            "applied_date": applied_date_str,
            "role": role,
            "status": status_value,
            "created_at": now_iso,
            "updated_at": now_iso
        }

        # ✅ Insert into MongoDB
        try:
            db.applications.insert_one(application_doc)
            print(f"✅ Inserted into MongoDB: {application_id}")
        except Exception as e:
            print("❌ MongoDB insert failed:", e)
            return jsonify({"error": "Database insert failed"}), 500

        # ✅ Also append into CSV file
        try:
            rounds_summary = "; ".join([f"{r['name']} ({r['date']})" for r in sanitized_rounds])
            
            # Create new row data
            new_row = {
                "Application ID": application_id,
                "User ID": user_id,
                "Applicant Name": applicant_name,
                "Company": company,
                "Role": role,
                "Email": email_value,
                "Applied Date": applied_date_str,
                "Interview Rounds": rounds_summary,
                "Status": status_value,
                "Created At": now_iso
            }
            
            # Check if CSV file exists and has content
            file_exists = os.path.exists(CSV_FILE) and os.path.getsize(CSV_FILE) > 0
            
            # Create DataFrame and append to CSV
            df_new = pd.DataFrame([new_row])
            df_new.to_csv(CSV_FILE, mode='a', header=not file_exists, index=False)
            
            print(f"✅ Appended to CSV: {application_id}")
                
        except PermissionError:
            print(f"⚠️ CSV file is locked (probably open in Excel). Application saved to database only.")
        except Exception as e:
            print(f"❌ Failed to write to CSV: {e}")

        # ✅ Send confirmation email automatically
        try:
            subject, body = email_service.get_application_confirmation_template(
                applicant_name, company, role, sanitized_rounds
            )
            success, message = email_service.send_email(email_value, subject, body)
            if success:
                print(f"✅ Confirmation email sent to {email_value}")
            else:
                print(f"⚠️ Failed to send email to {email_value}: {message}")
        except Exception as e:
            print(f"⚠️ Email sending failed: {e}")

        print("Application processing completed")
        print("="*60 + "\n")
        return jsonify({"status": "success", "application_id": application_id}), 201

    except Exception as e:
        print(f"❌ Exception in apply endpoint: {e}")
        return jsonify({"error": f"Backend error: {str(e)}"}), 500

from flask import Blueprint, request, jsonify
import os
from .email_service import EmailService

email_bp = Blueprint("email", __name__)
email_service = EmailService()

# CSV File Path
CSV_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "applications.csv")

@email_bp.route("/send-confirmation-emails", methods=["POST"])
def send_confirmation_emails():
    """Send confirmation emails to all applicants in CSV"""
    try:
        if not os.path.exists(CSV_FILE):
            return jsonify({"error": "Applications CSV file not found"}), 404
        
        results = email_service.send_bulk_emails_from_csv(CSV_FILE, 'confirmation')
        
        successful = sum(1 for r in results if r.get('success', False))
        failed = len(results) - successful
        
        return jsonify({
            "status": "completed",
            "total_emails": len(results),
            "successful": successful,
            "failed": failed,
            "results": results
        }), 200
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@email_bp.route("/send-status-updates", methods=["POST"])
def send_status_updates():
    """Send status update emails to all applicants in CSV"""
    try:
        if not os.path.exists(CSV_FILE):
            return jsonify({"error": "Applications CSV file not found"}), 404
        
        results = email_service.send_bulk_emails_from_csv(CSV_FILE, 'status_update')
        
        successful = sum(1 for r in results if r.get('success', False))
        failed = len(results) - successful
        
        return jsonify({
            "status": "completed",
            "total_emails": len(results),
            "successful": successful,
            "failed": failed,
            "results": results
        }), 200
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@email_bp.route("/send-single-email", methods=["POST"])
def send_single_email():
    """Send email to a specific applicant"""
    try:
        data = request.get_json()
        
        required_fields = ['email', 'name', 'company', 'role', 'email_type']
        missing_fields = [field for field in required_fields if field not in data]
        if missing_fields:
            return jsonify({"error": f"Missing required fields: {', '.join(missing_fields)}"}), 400
        
        email = data['email']
        name = data['name']
        company = data['company']
        role = data['role']
        email_type = data['email_type']
        
        if email_type == 'confirmation':
            rounds = data.get('rounds', [])
            subject, body = email_service.get_application_confirmation_template(name, company, role, rounds)
        elif email_type == 'status_update':
            status = data.get('status', 'applied')
            subject, body = email_service.get_status_update_template(name, company, role, status)
        else:
            return jsonify({"error": "Invalid email_type. Use 'confirmation' or 'status_update'"}), 400
        
        success, message = email_service.send_email(email, subject, body)
        
        if success:
            return jsonify({"status": "success", "message": message}), 200
        else:
            return jsonify({"status": "failed", "error": message}), 500
            
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@email_bp.route("/test-email", methods=["POST"])
def test_email():
    """Test email configuration"""
    try:
        data = request.get_json()
        test_email = data.get('email', email_service.email_address)
        
        subject = "Test Email - Job Application Tracker"
        body = "This is a test email to verify your email configuration is working correctly."
        
        success, message = email_service.send_email(test_email, subject, body)
        
        if success:
            return jsonify({"status": "success", "message": "Test email sent successfully"}), 200
        else:
            return jsonify({"status": "failed", "error": message}), 500
            
    except Exception as e:
        return jsonify({"error": str(e)}), 500
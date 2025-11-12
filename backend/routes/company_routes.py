from flask import Blueprint, request, jsonify
from models import CompanySchema
from database import db
from datetime import datetime, timezone
from bson import ObjectId
from bson.errors import InvalidId

companies_bp = Blueprint("companies_bp", __name__)

company_schema = CompanySchema()
company_list_schema = CompanySchema(many=True)

COMPANIES_COLLECTION = db["companies"]

@companies_bp.route("/health", methods=["GET"])
def health_check():
    """Health check endpoint for companies service"""
    try:
        # Check database connection
        db.command('ping')
        
        # Check collection access
        count = COMPANIES_COLLECTION.count_documents({})
        
        # Test schema
        test_data = {
            "name": "Test",
            "application_link": "https://example.com"
        }
        schema_errors = company_schema.validate(test_data)
        
        return jsonify({
            "status": "healthy",
            "database": "connected",
            "collection": "accessible",
            "companies_count": count,
            "schema": "valid" if not schema_errors else "invalid",
            "schema_errors": schema_errors
        }), 200
        
    except Exception as e:
        return jsonify({
            "status": "unhealthy",
            "error": str(e)
        }), 500

@companies_bp.route("/add", methods=["POST"], strict_slashes=False)
def add_company():
    try:
        print("[company_routes] add_company called")
        
        # Check if database is available
        if COMPANIES_COLLECTION is None:
            print("[company_routes] Database collection not available")
            return jsonify({
                "error": "Database connection failed",
                "detail": "Companies collection is not available"
            }), 500
        
        data = request.json or {}
        print(f"[company_routes] Received data: {data}")
        
        # Check if data is empty
        if not data:
            print("[company_routes] No data received")
            return jsonify({
                "error": "No data provided",
                "detail": "Request body is empty or invalid JSON"
            }), 400
        
        # Validate data against schema
        errors = company_schema.validate(data)
        if errors:
            print(f"[company_routes] Validation errors: {errors}")
            return jsonify({"errors": errors}), 400

        # Create company document
        company = {
            "name": data["name"],
            "industry": data.get("industry", ""),
            "location": data.get("location", ""),
            "application_link": data["application_link"],
            "created_at": datetime.now(timezone.utc).isoformat()
        }
        print(f"[company_routes] Prepared company document: {company}")
        
        # Test database connection before insertion
        try:
            # Ping the database to ensure connection is active
            db.command('ping')
        except Exception as db_error:
            print(f"[company_routes] Database ping failed: {str(db_error)}")
            return jsonify({
                "error": "Database connection failed",
                "detail": "Cannot connect to database"
            }), 500
        
        # Insert into MongoDB
        result = COMPANIES_COLLECTION.insert_one(company)
        company_id = result.inserted_id
        company["_id"] = str(company_id)
        print(f"[company_routes] Successfully inserted company with ID: {company_id}")
        
        return jsonify({
            "message": "Company added successfully",
            "company": company
        }), 201
        
    except KeyError as e:
        print(f"[company_routes] Missing required field: {str(e)}")
        return jsonify({
            "error": "Missing required field",
            "detail": f"Required field missing: {str(e)}"
        }), 400
    except Exception as e:
        import traceback
        print("[company_routes] add_company error:")
        print(f"Error type: {type(e).__name__}")
        print(f"Error message: {str(e)}")
        traceback.print_exc()
        return jsonify({
            "error": "Failed to add company",
            "detail": str(e)
        }), 500

@companies_bp.route("/", methods=["GET"], strict_slashes=False)
def get_companies():
    try:
        print("[company_routes] Fetching from MongoDB...")
        raw_companies = list(COMPANIES_COLLECTION.find())
        print(f"[company_routes] Found {len(raw_companies)} companies")
        
        companies = []
        for company in raw_companies:
            try:
                company_copy = dict(company)
                company_copy['id'] = str(company_copy.pop('_id'))
                companies.append(company_copy)
            except Exception as e:
                print(f"[company_routes] Error processing company: {str(e)}")
                continue
        
        print(f"[company_routes] Returning {len(companies)} companies")
        return jsonify(companies), 200
            
    except Exception as e:
        import traceback
        print("[company_routes] get_companies error:")
        print(f"Error type: {type(e).__name__}")
        print(f"Error message: {str(e)}")
        traceback.print_exc()
        return jsonify({"error": "Failed to fetch companies", "detail": str(e)}), 500

@companies_bp.route("/<company_id>", methods=["GET"])
def get_company(company_id):
    try:
        object_id = ObjectId(company_id)
        company = COMPANIES_COLLECTION.find_one({"_id": object_id})
        if not company:
            return jsonify({"detail": "Company not found"}), 404

        company["id"] = str(company["_id"])
        company.pop("_id")
        return jsonify(company_schema.dump(company)), 200
    except InvalidId:
        return jsonify({"detail": "Invalid company id"}), 400
    except Exception:
        return jsonify({"error": "Operation failed"}), 500

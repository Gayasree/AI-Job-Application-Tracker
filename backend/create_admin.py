from database import db
from auth import hash_password
import uuid
from datetime import datetime, timezone

# ------------------ Admin user details ------------------
admin_data = {
    "_id": str(uuid.uuid4()),
    "name": "Admin",
    "email": "admin@jobtracker.com",
    "password": hash_password("admin123"),  # hashed password
    "dob": datetime.strptime("2005-11-22", "%Y-%m-%d"),
    "age": 20,
    "skills": ["Management", "Analytics"],
    "role": "Admin",
    "created_at": datetime.now(timezone.utc).isoformat()
}

# ------------------ Check if admin already exists ------------------
existing_admin = db.users.find_one({"email": "admin@jobtracker.com"})
if existing_admin:
    db.users.update_one(
        {"_id": existing_admin["_id"]},
        {"$set": {
            "name": admin_data["name"],
            "password": admin_data["password"],
            "skills": admin_data["skills"],
            "role": admin_data["role"],
            "updated_at": datetime.now(timezone.utc).isoformat()
        }}
    )
    print("Admin user already existed — password reset to default.")
else:
    db.users.insert_one(admin_data)
    print("Admin user created successfully!")

print("Email: admin@jobtracker.com")
print("Password: admin123")

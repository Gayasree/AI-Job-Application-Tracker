#!/usr/bin/env python3
"""
Test script to verify CSV writing functionality
"""
import os
import pandas as pd
from datetime import datetime, timezone
import uuid

# Test CSV file path (same logic as in applications.py)
CSV_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "test_applications.csv")

print(f"CSV file path: {CSV_FILE}")
print(f"Current working directory: {os.getcwd()}")
print(f"Script directory: {os.path.dirname(os.path.abspath(__file__))}")

# Test data
test_data = {
    "Application ID": str(uuid.uuid4()),
    "User ID": "test_user_123",
    "Applicant Name": "Test User",
    "Company": "Test Company",
    "Role": "Software Engineer",
    "Email": "test@example.com",
    "Applied Date": "2024-01-15",
    "Interview Rounds": "Technical Round (2024-01-20); HR Round (2024-01-22)",
    "Status": "applied",
    "Created At": datetime.now(timezone.utc).isoformat()
}

try:
    # Test CSV writing
    print("\nTesting CSV writing...")
    
    if os.path.exists(CSV_FILE) and os.path.getsize(CSV_FILE) > 0:
        # File exists with content, append without header
        df_new = pd.DataFrame([test_data])
        df_new.to_csv(CSV_FILE, mode='a', header=False, index=False)
        print("SUCCESS: Appended to existing CSV file.")
    else:
        # File doesn't exist or is empty, create with header
        df_new = pd.DataFrame([test_data])
        df_new.to_csv(CSV_FILE, mode='w', header=True, index=False)
        print("SUCCESS: Created new CSV file with header.")
    
    # Verify the file was created and has content
    if os.path.exists(CSV_FILE):
        file_size = os.path.getsize(CSV_FILE)
        print(f"SUCCESS: CSV file created successfully. Size: {file_size} bytes")
        
        # Read and display the content
        df_read = pd.read_csv(CSV_FILE)
        print(f"SUCCESS: CSV file contains {len(df_read)} rows")
        print("\nCSV Content:")
        print(df_read.to_string(index=False))
    else:
        print("ERROR: CSV file was not created")
        
except Exception as e:
    print(f"ERROR: {e}")
    import traceback
    traceback.print_exc()
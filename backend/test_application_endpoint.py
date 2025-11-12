#!/usr/bin/env python3
"""
Test the application endpoint CSV writing functionality
"""
import requests
import json
import os
from datetime import datetime

# Test data
test_application = {
    "user_id": "test_user_123",
    "applicant_name": "John Doe",
    "company": "Tech Corp",
    "role": "Software Engineer",
    "email": "john.doe@example.com",
    "applied_date": "2024-01-15",
    "rounds": [
        {
            "name": "Technical Round",
            "date": "2024-01-20T10:00:00Z"
        },
        {
            "name": "HR Round", 
            "date": "2024-01-22T14:00:00Z"
        }
    ],
    "status": "applied"
}

# Check if Flask app is running
try:
    response = requests.post(
        "http://localhost:5000/applications/apply",
        json=test_application,
        headers={"Content-Type": "application/json"}
    )
    
    print(f"Response Status: {response.status_code}")
    print(f"Response Body: {response.text}")
    
    if response.status_code == 201:
        print("SUCCESS: Application submitted successfully")
        
        # Check if CSV file was created/updated
        csv_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "applications.csv")
        if os.path.exists(csv_file):
            file_size = os.path.getsize(csv_file)
            print(f"SUCCESS: CSV file exists with size {file_size} bytes")
            
            # Read and display CSV content
            import pandas as pd
            try:
                df = pd.read_csv(csv_file)
                print(f"SUCCESS: CSV contains {len(df)} rows")
                print("\nCSV Content:")
                print(df.to_string(index=False))
            except Exception as e:
                print(f"ERROR reading CSV: {e}")
        else:
            print("ERROR: CSV file was not created")
    else:
        print(f"ERROR: Application submission failed with status {response.status_code}")
        
except requests.exceptions.ConnectionError:
    print("ERROR: Cannot connect to Flask app. Make sure it's running on http://localhost:5000")
except Exception as e:
    print(f"ERROR: {e}")
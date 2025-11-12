import requests
import json

def test_backend_connection():
    """Test if backend is running and accessible"""
    try:
        response = requests.get("http://127.0.0.1:8000/", timeout=5)
        if response.status_code == 200:
            print("✅ Backend is running successfully!")
            print(f"Response: {response.json()}")
            return True
        else:
            print(f"❌ Backend returned status code: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to backend. Make sure it's running on port 8000.")
        return False
    except Exception as e:
        print(f"❌ Error connecting to backend: {e}")
        return False

def test_database_connection():
    """Test if database connection is working"""
    try:
        response = requests.get("http://127.0.0.1:8000/db-status", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print("✅ Database connection is working!")
            print(f"Database: {data.get('database')}")
            print(f"Collections: {len(data.get('collections', []))}")
            return True
        else:
            print(f"❌ Database check failed with status: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Database connection test failed: {e}")
        return False

if __name__ == "__main__":
    print("🔍 Testing Backend and Database Connections...\n")
    
    backend_ok = test_backend_connection()
    print()
    
    if backend_ok:
        db_ok = test_database_connection()
        print()
        
        if backend_ok and db_ok:
            print("🎉 All connections are working! Your frontend should be able to connect.")
        else:
            print("⚠️  Some connections failed. Check the backend logs.")
    else:
        print("⚠️  Backend is not running. Start it first with: python backend/app.py")
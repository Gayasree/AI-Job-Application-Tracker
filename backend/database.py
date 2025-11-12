from pymongo import MongoClient
import os
from dotenv import load_dotenv
from pymongo.errors import ConnectionFailure
import sys

# Load environment variables
load_dotenv()

IS_DB_CONNECTED = False
DB_ERROR = None
client = None
db = None

# Get MongoDB connection string
MONGO_URI = os.getenv("MONGO_URI", "mongodb+srv://gayasree_db:Gayasree22@cluster0.cag01xv.mongodb.net/job_application_tracker?retryWrites=true&w=majority&appName=Cluster0")
DB_NAME = "job_application_tracker"

try:
    print("\nTrying to connect to MongoDB...")
    client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
    client.admin.command('ping')
    db = client[DB_NAME]
    IS_DB_CONNECTED = True
    print("Connected to MongoDB successfully!")
    print(f"Database: {DB_NAME}")
    collections = db.list_collection_names()
    if collections:
        print("\nAvailable collections:")
        for collection in collections:
            count = db[collection].count_documents({})
            print(f"   - {collection} ({count} documents)")
    else:
        print("\nNo collections found yet")
    print(f"\nConnection summary -> connected={IS_DB_CONNECTED}")
except ConnectionFailure as e:
    DB_ERROR = str(e)
    print(f"\nFailed to connect to MongoDB: {DB_ERROR}")
    print("\nDebug information:")
    print(f"   - Check if MongoDB Atlas is running")
    print(f"   - Verify your connection string")
    print(f"   - Ensure your IP is whitelisted in MongoDB Atlas")
    IS_DB_CONNECTED = False
except Exception as e:
    DB_ERROR = str(e)
    print(f"\nAn error occurred: {DB_ERROR}")
    IS_DB_CONNECTED = False

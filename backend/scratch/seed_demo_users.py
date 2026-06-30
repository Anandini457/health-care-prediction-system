from pymongo import MongoClient
import os
from dotenv import load_dotenv

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
DB_NAME = "no_show_prediction"

def seed_demo_users():
    client = MongoClient(MONGO_URI)
    db = client[DB_NAME]
    
    # Optional reset
    db.users.delete_many({})
    
    demo_users = [
      {
        "email": "admin@demo.com",
        "password": "admin123",
        "role": "admin",
        "name": "System Admin"
      },
      {
        "email": "doctor@demo.com",
        "password": "doctor123",
        "role": "doctor",
        "doctor_id": "D201",
        "name": "Dr. Priya Reddy"
      },
      {
        "email": "patient@demo.com",
        "password": "patient123",
        "role": "patient",
        "patient_id": "P1001",
        "name": "Rahul Sharma"
      }
    ]
    
    db.users.insert_many(demo_users)
    print(f"Successfully seeded {len(demo_users)} demo users.")

if __name__ == "__main__":
    seed_demo_users()

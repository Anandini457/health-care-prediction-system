from pymongo import MongoClient
import bcrypt

db = MongoClient('mongodb://localhost:27017/')['no_show_prediction']

# Ensure demo users exist with correct structure
hashed = bcrypt.hashpw('123456'.encode(), bcrypt.gensalt()).decode()

# Admin
db.users.update_one(
    {'username': 'admin'},
    {"$set": {
        'password': hashed,
        'role': 'admin',
        'name': 'Admin User',
        'full_name': 'Admin User'
    }},
    upsert=True
)

# Doctor d1001
db.users.update_one(
    {'username': 'd1001'},
    {"$set": {
        'password': hashed,
        'role': 'doctor',
        'name': 'Dr. Doctor 1',
        'full_name': 'Dr. Doctor 1',
        'doctor_id': 'D1001'
    }},
    upsert=True
)

# Patient p1001
db.users.update_one(
    {'username': 'p1001'},
    {"$set": {
        'password': hashed,
        'role': 'patient',
        'name': 'Patient 1',
        'full_name': 'Patient 1',
        'patient_id': 'P1001'
    }},
    upsert=True
)

print("✓ Demo users fixed: admin, d1001, p1001 (password: 123456)")

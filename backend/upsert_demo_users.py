import bcrypt
from pymongo import MongoClient

db = MongoClient('mongodb://localhost:27017/')['no_show_prediction']

demos = [
    {'username': 'admin',   'password': 'admin123',   'role': 'admin',   'full_name': 'Admin User'},
    {'username': 'doctor',  'password': 'doctor123',  'role': 'doctor',  'full_name': 'Doctor User'},
    {'username': 'patient', 'password': 'patient123', 'role': 'patient', 'full_name': 'Patient User', 'patient_id': 'P1001'},
]

for u in demos:
    hashed = bcrypt.hashpw(u['password'].encode(), bcrypt.gensalt()).decode()
    doc = {**u, 'password': hashed}
    db.users.update_one({'username': u['username']}, {'$set': doc}, upsert=True)
    print(f"Upserted: {u['username']} / {u['password']}")

print("Done.")

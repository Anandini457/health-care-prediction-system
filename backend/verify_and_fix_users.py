from pymongo import MongoClient
import bcrypt

db = MongoClient('mongodb://localhost:27017/')['no_show_prediction']

print("=== Verifying User Records ===\n")

# Check all users
users = list(db.users.find({}, {'username': 1, 'role': 1, 'name': 1, 'full_name': 1, 'patient_id': 1, 'doctor_id': 1, '_id': 0}))
print(f"Total users: {len(users)}")

# Fix users missing name fields
fixed = 0
for user in db.users.find():
    updates = {}
    
    # Ensure name and full_name exist
    if not user.get('name') and not user.get('full_name'):
        updates['name'] = user['username']
        updates['full_name'] = user['username']
    elif not user.get('name'):
        updates['name'] = user.get('full_name', user['username'])
    elif not user.get('full_name'):
        updates['full_name'] = user.get('name', user['username'])
    
    # Ensure role is lowercase
    if user.get('role') and user['role'] != user['role'].lower():
        updates['role'] = user['role'].lower()
    
    if updates:
        db.users.update_one({'_id': user['_id']}, {"$set": updates})
        fixed += 1

print(f"✓ Fixed {fixed} user records")

# Verify patients have corresponding user records
patients_without_users = 0
for patient in db.patients.find({'patient_id': {'$exists': True}}):
    pid = patient['patient_id']
    user = db.users.find_one({'patient_id': pid})
    if not user:
        patients_without_users += 1

print(f"Patients without user records: {patients_without_users}")

# Verify doctors have corresponding user records
doctors_without_users = 0
for doctor in db.doctors.find({'doctor_id': {'$exists': True}}):
    did = doctor['doctor_id']
    user = db.users.find_one({'doctor_id': did})
    if not user:
        doctors_without_users += 1

print(f"Doctors without user records: {doctors_without_users}")

print("\n=== Sample Users ===")
for u in list(db.users.find({}, {'username': 1, 'name': 1, 'role': 1, '_id': 0}).limit(5)):
    print(f"  {u.get('username')} - {u.get('name')} ({u.get('role')})")

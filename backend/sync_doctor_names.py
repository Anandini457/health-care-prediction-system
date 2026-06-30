from pymongo import MongoClient

db = MongoClient('mongodb://localhost:27017/')['no_show_prediction']

print("=== Syncing Doctor Names ===\n")

# Sync doctor names from doctors collection to users collection
synced = 0
for doctor in db.doctors.find({'doctor_id': {'$exists': True}}):
    doctor_id = doctor['doctor_id']
    doctor_name = doctor.get('doctor_name', '')
    
    # Update corresponding user record
    result = db.users.update_one(
        {'doctor_id': doctor_id},
        {"$set": {
            'name': doctor_name,
            'full_name': doctor_name
        }}
    )
    
    if result.modified_count > 0:
        print(f"Synced: {doctor_id} → {doctor_name}")
        synced += 1

print(f"\n✓ Synced {synced} doctor names")

# Verify d1001
u = db.users.find_one({'username': 'd1001'})
print(f"\nVerification: d1001 → {u.get('name')}")

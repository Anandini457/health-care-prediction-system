from pymongo import MongoClient

db = MongoClient('mongodb://localhost:27017/')['no_show_prediction']

# Link demo users to their patient/doctor IDs
db.users.update_one({'username': 'p1001'}, {"$set": {'patient_id': 'P1001'}})
db.users.update_one({'username': 'd1001'}, {"$set": {'doctor_id': 'D1001'}})

print("✓ Linked p1001 → P1001, d1001 → D1001")

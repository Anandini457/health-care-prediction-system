from pymongo import MongoClient

db = MongoClient('mongodb://localhost:27017/')['no_show_prediction']

# Check patients assigned to D1001
patients = list(db.patients.find({'doctor_id': 'D1001'}, {'name': 1, 'patient_id': 1, '_id': 0}))
print(f"Patients assigned to D1001: {len(patients)}")
for p in patients[:10]:
    print(f"  {p.get('patient_id')} - {p.get('name')}")

# Check if John, Bob, etc. exist in database
dummy_names = ['John Doe', 'Bob Johnson', 'Alice Smith', 'Charlie Brown']
print(f"\nChecking for dummy names in database:")
for name in dummy_names:
    count = db.patients.count_documents({'name': name})
    print(f"  {name}: {count} records")

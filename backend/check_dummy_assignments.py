from pymongo import MongoClient

db = MongoClient('mongodb://localhost:27017/')['no_show_prediction']

dummy_names = [
    'John Doe', 'Bob Johnson', 'Alice Smith', 'Charlie Brown', 'Jane Smith',
    'Michael Brown', 'Emily Davis', 'Chris Wilson', 'Diana Prince', 'Evan Wright',
    'Fiona Gallagher', 'George Clark', 'Hannah Abbott', 'Ian Somerhalder', 'Jenny Calendar'
]

print("=== Dummy Name Assignments ===\n")
for name in dummy_names:
    p = db.patients.find_one({'name': name})
    if p:
        print(f"{name} ({p.get('patient_id')}): doctor_id={p.get('doctor_id')}")

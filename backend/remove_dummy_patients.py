from pymongo import MongoClient

db = MongoClient('mongodb://localhost:27017/')['no_show_prediction']

# Western/dummy names to remove
dummy_names = [
    'John Doe', 'Bob Johnson', 'Alice Smith', 'Charlie Brown', 'Jane Smith',
    'Michael Brown', 'Emily Davis', 'Chris Wilson', 'Diana Prince', 'Evan Wright',
    'Fiona Gallagher', 'George Clark', 'Hannah Abbott', 'Ian Somerhalder', 'Jenny Calendar'
]

print("=== Removing Dummy Patient Records ===\n")

for name in dummy_names:
    result = db.patients.delete_one({'name': name})
    if result.deleted_count > 0:
        print(f"✓ Deleted: {name}")

# Also remove their user accounts if they exist
for name in dummy_names:
    # Find patient_id first
    # Since we deleted patients, check users with these names
    result = db.users.delete_many({'name': name})
    if result.deleted_count > 0:
        print(f"✓ Deleted user account for: {name}")

print(f"\n✓ Cleanup complete")
print(f"Remaining patients: {db.patients.count_documents({})}")

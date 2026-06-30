from pymongo import MongoClient

db = MongoClient('mongodb://localhost:27017/')['no_show_prediction']

# Common male and female name patterns
MALE_NAMES = [
    'Rahul', 'Amit', 'Vikram', 'Arjun', 'Ravi', 'John', 'Michael', 'Chris', 'Bob', 'Charlie',
    'Evan', 'George', 'Ian', 'Karan', 'Deepak', 'Suresh', 'Rohit', 'Nikhil', 'Manish', 'Aditya',
    'Sanjay', 'Vijay', 'Harish', 'Rajesh', 'Mohan', 'Arun', 'Chirag', 'Farhan', 'Hemant', 'Jayesh',
    'Lokesh', 'Naveen', 'Ojas', 'Qasim', 'Sachin', 'Uday', 'Wasim', 'Yash', 'Abhinav', 'Bharat',
    'Dinesh', 'Firoz', 'Girish', 'Irfan', 'Kiran', 'Lalit', 'Neeraj', 'Omkar', 'Quamar', 'Shyam',
    'Vinod', 'Waqar', 'Xander', 'Zaheer', 'Aarav', 'Chandan', 'Elan', 'Gaurav', 'Jagdish', 'Laxman',
    'Naresh', 'Omprakash', 'Qadir', 'Ramesh', 'James', 'Leon', 'Raj'
]

FEMALE_NAMES = [
    'Anjali', 'Sneha', 'Pooja', 'Neha', 'Divya', 'Jane', 'Emily', 'Alice', 'Diana', 'Fiona',
    'Hannah', 'Jenny', 'Priya', 'Sunita', 'Meera', 'Kavya', 'Ananya', 'Shreya', 'Lakshmi', 'Pallavi',
    'Rekha', 'Nandini', 'Swati', 'Geeta', 'Sunita', 'Bhavna', 'Disha', 'Esha', 'Gauri', 'Isha',
    'Kavita', 'Madhuri', 'Poonam', 'Ritu', 'Tanvi', 'Vandana', 'Xenia', 'Zara', 'Chitra', 'Ekta',
    'Hina', 'Jyoti', 'Mona', 'Preethi', 'Rashmi', 'Tara', 'Uma', 'Yamini', 'Bina', 'Deepika',
    'Fatima', 'Harini', 'Indira', 'Kamla', 'Mamta', 'Padma', 'Sarah', 'Emma'
]

print("=== Fixing Gender Mismatches ===\n")

fixed = 0
for patient in db.patients.find():
    name = patient.get('name', '')
    first_name = name.split()[0] if name else ''
    current_gender = patient.get('gender')
    correct_gender = None
    
    # Determine correct gender based on first name
    if first_name in MALE_NAMES:
        correct_gender = 'Male'
    elif first_name in FEMALE_NAMES:
        correct_gender = 'Female'
    
    # Update if mismatch found
    if correct_gender and current_gender != correct_gender:
        db.patients.update_one(
            {'_id': patient['_id']},
            {"$set": {'gender': correct_gender}}
        )
        print(f"Fixed: {name} ({patient.get('patient_id')}) - {current_gender} → {correct_gender}")
        fixed += 1

print(f"\n✓ Fixed {fixed} gender mismatches")

# Show sample results
print("\n=== Sample Patients ===")
for p in db.patients.find({}, {'name': 1, 'gender': 1, 'patient_id': 1, '_id': 0}).limit(10):
    print(f"  {p.get('name')} ({p.get('patient_id')}) - {p.get('gender')}")

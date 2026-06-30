"""
Patches patient and doctor names in no_show_prediction DB with real names.
Run once: python fix_names.py
"""
from pymongo import MongoClient

db = MongoClient('mongodb://localhost:27017/')['no_show_prediction']

PATIENT_NAMES = [
    "Rahul Sharma","Anjali Verma","Amit Kumar","Sneha Reddy","Vikram Singh",
    "Pooja Mehta","Arjun Patel","Neha Gupta","Ravi Teja","Divya Sharma",
    "John Doe","Jane Smith","Michael Brown","Emily Davis","Chris Wilson",
    "Alice Smith","Bob Johnson","Charlie Brown","Diana Prince","Evan Wright",
    "Fiona Gallagher","George Clark","Hannah Abbott","Ian Somerhalder","Jenny Calendar",
    "Priya Nair","Karan Malhotra","Sunita Rao","Deepak Joshi","Meera Iyer",
    "Suresh Pillai","Kavya Menon","Rohit Desai","Ananya Bose","Nikhil Tiwari",
    "Shreya Kapoor","Manish Dubey","Lakshmi Nair","Aditya Sinha","Pallavi Jain",
    "Sanjay Gupta","Rekha Sharma","Vijay Kumar","Nandini Rao","Harish Patel",
    "Swati Mishra","Rajesh Verma","Geeta Singh","Mohan Das","Sunita Kumari",
    "Arun Nair","Bhavna Shah","Chirag Mehta","Disha Pandey","Esha Trivedi",
    "Farhan Qureshi","Gauri Joshi","Hemant Yadav","Isha Malhotra","Jayesh Patel",
    "Kavita Reddy","Lokesh Sharma","Madhuri Iyer","Naveen Kumar","Ojas Desai",
    "Poonam Tiwari","Qasim Ali","Ritu Bhatia","Sachin Nair","Tanvi Kapoor",
    "Uday Menon","Vandana Srivastava","Wasim Khan","Xenia D'Souza","Yash Agarwal",
    "Zara Hussain","Abhinav Rao","Bharat Jain","Chitra Pillai","Dinesh Mishra",
    "Ekta Verma","Firoz Sheikh","Girish Nambiar","Hina Ansari","Irfan Shaikh",
    "Jyoti Pandey","Kiran Bose","Lalit Tiwari","Mona Gupta","Neeraj Soni",
    "Omkar Patil","Preethi Nair","Quamar Siddiqui","Rashmi Dubey","Shyam Yadav",
    "Tara Krishnan","Uma Shankar","Vinod Chandra","Waqar Ahmed","Xander Fernandes",
    "Yamini Reddy","Zaheer Khan","Aarav Mehta","Bina Joshi","Chandan Roy",
    "Deepika Nair","Elan Sharma","Fatima Begum","Gaurav Tiwari","Harini Pillai",
    "Indira Rao","Jagdish Patel","Kamla Devi","Laxman Singh","Mamta Verma",
    "Naresh Kumar","Omprakash Yadav","Padma Iyer","Qadir Hussain","Ramesh Gupta",
    "Savita Sharma","Tarun Bhatia","Usha Nair","Varun Kapoor","Waseem Mirza",
]

DOCTOR_NAMES = [
    "Dr. Rahul Mehta","Dr. Priya Sharma","Dr. Arjun Nair","Dr. Sneha Reddy","Dr. Vikram Patel",
    "Dr. Anjali Iyer","Dr. Suresh Kumar","Dr. Kavya Menon","Dr. Rohit Desai","Dr. Meera Joshi",
    "Dr. Aditya Rao","Dr. Pallavi Singh","Dr. Karan Dubey","Dr. Divya Kapoor","Dr. Nikhil Tiwari",
    "Dr. Sarah Mitchell","Dr. James Patel","Dr. Emma Davies","Dr. Leon Wright","Dr. Alice Chen",
    "Dr. Raj Kapoor","Dr. Deepak Nair","Dr. Sunita Pillai","Dr. Harish Verma","Dr. Geeta Sharma",
    "Dr. Mohan Das","Dr. Swati Mishra","Dr. Arun Bose","Dr. Bhavna Shah","Dr. Chirag Mehta",
    "Dr. Disha Pandey","Dr. Farhan Qureshi","Dr. Gauri Joshi","Dr. Hemant Yadav","Dr. Isha Malhotra",
    "Dr. Jayesh Reddy","Dr. Kavita Iyer","Dr. Lokesh Kumar","Dr. Madhuri Desai","Dr. Naveen Tiwari",
    "Dr. Poonam Bhatia","Dr. Ritu Nair","Dr. Sachin Kapoor","Dr. Tanvi Menon","Dr. Uday Srivastava",
    "Dr. Vandana Rao","Dr. Wasim Khan","Dr. Yash Agarwal","Dr. Zara Hussain","Dr. Abhinav Jain",
    "Dr. Bharat Pillai","Dr. Chitra Mishra","Dr. Dinesh Verma","Dr. Ekta Sheikh","Dr. Firoz Nambiar",
    "Dr. Girish Ansari","Dr. Hina Pandey","Dr. Irfan Bose","Dr. Jyoti Tiwari","Dr. Kiran Gupta",
    "Dr. Lalit Soni","Dr. Mona Patil","Dr. Neeraj Nair","Dr. Omkar Siddiqui","Dr. Preethi Dubey",
    "Dr. Rashmi Yadav","Dr. Shyam Krishnan","Dr. Tara Shankar","Dr. Uma Chandra","Dr. Vinod Ahmed",
    "Dr. Waqar Fernandes","Dr. Yamini Reddy","Dr. Zaheer Khan","Dr. Aarav Mehta","Dr. Bina Joshi",
    "Dr. Chandan Roy","Dr. Deepika Nair","Dr. Elan Sharma","Dr. Fatima Begum","Dr. Gaurav Tiwari",
]

PROFESSIONS = [
    "Cardiologist","Dermatologist","Neurologist","Orthopedic","Pediatrician",
    "General Physician","Psychiatrist","Oncologist","Radiologist","Endocrinologist",
]

# Patch patients
patients = list(db.patients.find({}, {"_id":1,"patient_id":1}))
patients.sort(key=lambda x: x.get("patient_id",""))
for i, p in enumerate(patients):
    name = PATIENT_NAMES[i] if i < len(PATIENT_NAMES) else f"Patient {i+1}"
    db.patients.update_one({"_id": p["_id"]}, {"$set": {"name": name}})

print(f"Patched {len(patients)} patient names")

# Patch doctors
doctors = list(db.doctors.find({}, {"_id":1,"doctor_id":1}))
doctors.sort(key=lambda x: x.get("doctor_id",""))
for i, d in enumerate(doctors):
    name = DOCTOR_NAMES[i] if i < len(DOCTOR_NAMES) else f"Dr. Doctor {i+1}"
    prof = PROFESSIONS[i % len(PROFESSIONS)]
    db.doctors.update_one({"_id": d["_id"]}, {"$set": {"doctor_name": name, "profession": prof}})

print(f"Patched {len(doctors)} doctor names")

# Verify
p = db.patients.find_one({})
d = db.doctors.find_one({})
print("Sample patient name:", p["name"])
print("Sample doctor name:", d["doctor_name"])

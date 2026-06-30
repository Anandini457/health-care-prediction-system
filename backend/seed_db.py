import random
from pymongo import MongoClient
import os
from dotenv import load_dotenv

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
DB_NAME = "healthschedule"

def get_db():
    client = MongoClient(MONGO_URI)
    return client[DB_NAME]

def calculate_risk_logic(prev_no_shows, distance, wait):
    score = (prev_no_shows * 2) + (distance * 0.3) + (wait * 0.5)
    if score <= 5:
        level = "LOW"
    elif score <= 10:
        level = "MEDIUM"
    else:
        level = "HIGH"
    return score, level

def seed_database():
    db = get_db()
    
    # 1. Clear existing data
    db.patients.drop()
    db.doctors.drop()
    db.users.drop()
    
    print("Dropped existing collections.")

    # 2. Seed Doctors
    professions = ["Cardiology", "Dermatology", "Orthopedic", "Neurology", "Pediatrics", "General Physician"]
    doctor_names = [
        "Dr. Aris", "Dr. Sarah Mitchell", "Dr. James Patel", "Dr. Priya Sharma", "Dr. Leon Wright",
        "Dr. Emma Davies", "Dr. Raj Kapoor", "Dr. Alice Chen", "Dr. Priya Reddy", "Dr. Rajesh Kumar"
    ]
    
    doctors = []
    for i, name in enumerate(doctor_names):
        doctors.append({
            "doctor_id": f"D{100 + i}",
            "doctor_name": name,
            "profession": random.choice(professions)
        })
    
    db.doctors.insert_many(doctors)
    print(f"Seeded {len(doctors)} doctors.")

    # 3. Seed Patients
    patient_names = [
        "John Doe", "Jane Smith", "Michael Brown", "Emily Davis", "Chris Wilson",
        "Alice Smith", "Bob Johnson", "Charlie Brown", "Diana Prince", "Evan Wright",
        "Fiona Gallagher", "George Clark", "Hannah Abbott", "Ian Somerhalder", "Jenny Calendar",
        "Rahul Sharma", "Anjali Verma", "Amit Kumar", "Sneha Reddy", "Vikram Singh",
        "Pooja Mehta", "Arjun Patel", "Neha Gupta", "Ravi Teja", "Divya Sharma"
    ]
    
    blood_groups = ["A+", "A-", "B+", "B-", "O+", "O-", "AB+", "AB-"]
    addresses = ["Downtown", "Uptown", "Suburbs", "City Center", "Lakeview", "Riverside"]
    
    patients = []
    for i, name in enumerate(patient_names):
        prev_no_shows = random.randint(0, 3)
        dist_km = random.randint(1, 20)
        wait_days = random.randint(1, 10)
        score, level = calculate_risk_logic(prev_no_shows, dist_km, wait_days)
        
        patients.append({
            "patient_id": f"P{1000 + i}",
            "name": name,
            "age": random.randint(18, 85),
            "gender": random.choice(["Male", "Female"]),
            "height": random.randint(150, 190),
            "weight": random.randint(50, 100),
            "address": random.choice(addresses),
            "blood_group": random.choice(blood_groups),
            "previous_no_shows": prev_no_shows,
            "distance_km": dist_km,
            "wait_days": wait_days,
            "risk_score": round(score, 2),
            "risk_level": level,
            # Add some history for patient portal
            "appointment_history": [
                {"date": "2024-03-15", "doctor": random.choice(doctor_names), "status": "Attended"},
                {"date": "2024-02-10", "doctor": random.choice(doctor_names), "status": "No-Show" if random.random() < 0.2 else "Attended"}
            ]
        })
    
    db.patients.insert_many(patients)
    print(f"Seeded {len(patients)} patients.")

    # 4. Seed Users for Login
    users = [
        {"username": "admin", "password": "123", "role": "admin"},
        {"username": "doctor", "password": "123", "role": "doctor"},
        {"username": "patient", "password": "123", "role": "patient", "patient_id": "P1000"}
    ]
    db.users.insert_many(users)
    print("Seeded demo users (admin/doctor/patient) with password '123'.")

    print("\nDatabase seeding completed successfully!")

if __name__ == "__main__":
    seed_database()

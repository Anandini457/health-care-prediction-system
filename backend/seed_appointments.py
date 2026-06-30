"""
Seeds appointments collection for all patients.
Run once: python seed_appointments.py
"""
from pymongo import MongoClient
from datetime import datetime, timedelta
import random

db = MongoClient('mongodb://localhost:27017/')['no_show_prediction']

patients = list(db.patients.find({}, {"patient_id": 1, "doctor_id": 1}))
doctors  = {d["doctor_id"]: d["doctor_name"] for d in db.doctors.find({}, {"doctor_id": 1, "doctor_name": 1})}

db.appointments.drop()

appointments = []
aid = 1001
today = datetime(2026, 4, 11)

for p in patients:
    pid    = p["patient_id"]
    did    = p.get("doctor_id", "D1001")
    dname  = doctors.get(did, "Unknown Doctor")

    # 1 upcoming
    upcoming_date = today + timedelta(days=random.randint(1, 30))
    appointments.append({
        "appointment_id": f"A{aid}",
        "patient_id":     pid,
        "doctor_id":      did,
        "doctor_name":    dname,
        "date":           upcoming_date.strftime("%Y-%m-%d"),
        "time":           f"{random.randint(9,16):02d}:00",
        "status":         "upcoming",
    })
    aid += 1

    # 2 history entries
    for offset, status in [(random.randint(30,90), "completed"), (random.randint(91,180), random.choice(["completed","cancelled"]))]:
        past_date = today - timedelta(days=offset)
        appointments.append({
            "appointment_id": f"A{aid}",
            "patient_id":     pid,
            "doctor_id":      did,
            "doctor_name":    dname,
            "date":           past_date.strftime("%Y-%m-%d"),
            "time":           f"{random.randint(9,16):02d}:00",
            "status":         status,
        })
        aid += 1

db.appointments.insert_many(appointments)
print(f"Seeded {len(appointments)} appointments for {len(patients)} patients")
print("upcoming:", db.appointments.count_documents({"status": "upcoming"}))
print("completed:", db.appointments.count_documents({"status": "completed"}))
print("cancelled:", db.appointments.count_documents({"status": "cancelled"}))

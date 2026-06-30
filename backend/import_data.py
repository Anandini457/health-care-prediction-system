"""
import_data.py — Safe data importer for no_show_prediction DB.

Supports CSV and JSON. Skips duplicates using unique fields.
Does NOT drop collections.

Usage:
    python import_data.py --patients patients.csv --doctors doctors.json
    python import_data.py --patients patients.json
    python import_data.py --doctors doctors.csv

Place dataset files in the backend/ folder before running.
"""

import os
import csv
import json
import argparse
import random
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
DB_NAME = "no_show_prediction"

# ─── Connection ───────────────────────────────────────────────────────────────

def get_db():
    client = MongoClient(MONGO_URI)
    return client[DB_NAME]

# ─── Loaders ─────────────────────────────────────────────────────────────────

def load_csv(file_path: str) -> list[dict]:
    """Load records from a CSV file."""
    with open(file_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return [row for row in reader]

def load_json(file_path: str) -> list[dict]:
    """Load records from a JSON file (list of objects)."""
    with open(file_path, encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, list):
        return data
    raise ValueError(f"Expected a JSON array in {file_path}, got {type(data)}")

def load_file(file_path: str) -> list[dict]:
    """Auto-detect CSV or JSON based on extension."""
    ext = os.path.splitext(file_path)[1].lower()
    if ext == ".csv":
        return load_csv(file_path)
    elif ext == ".json":
        return load_json(file_path)
    else:
        raise ValueError(f"Unsupported file type: {ext}. Use .csv or .json")

# ─── Schema transform ─────────────────────────────────────────────────────────

def _calc_risk(prev_no_shows, distance_km, wait_days):
    score = (prev_no_shows * 2) + (distance_km * 0.3) + (wait_days * 0.5)
    if score <= 5:
        level = "LOW"
    elif score <= 10:
        level = "MEDIUM"
    else:
        level = "HIGH"
    return round(score, 2), level

def transform_patient(row: dict, index: int) -> dict:
    """
    Map incoming fields to the schema routes.py expects:
      patient_id, name, age, gender, height, weight, address,
      blood_group, previous_no_shows, distance_km, wait_days,
      risk_score, risk_level, appointment_history
    """
    # Generate patient_id if missing
    patient_id = (
        row.get("patient_id") or
        row.get("PatientId") or
        row.get("id") or
        f"P{1000 + index}"
    )

    # Name fallback
    name = (
        row.get("name") or
        row.get("Name") or
        row.get("patient_name") or
        f"Patient {patient_id}"
    )

    age = int(row.get("age") or row.get("Age") or 30)
    gender_raw = row.get("gender") or row.get("Gender") or "0"
    gender = "Male" if str(gender_raw) in ("1", "Male", "male", "M") else "Female"

    prev_no_shows = int(row.get("previous_no_shows") or row.get("no_show") or 0)
    distance_km   = float(row.get("distance_km") or random.randint(1, 20))
    wait_days     = int(row.get("wait_days") or row.get("days_in_advance") or random.randint(1, 10))

    risk_score, risk_level = _calc_risk(prev_no_shows, distance_km, wait_days)

    return {
        "patient_id":        patient_id,
        "name":              name,
        "age":               age,
        "gender":            gender,
        "height":            int(row.get("height") or random.randint(155, 185)),
        "weight":            int(row.get("weight") or random.randint(50, 95)),
        "address":           row.get("address") or row.get("Neighbourhood") or "Unknown",
        "blood_group":       row.get("blood_group") or random.choice(["A+","A-","B+","B-","O+","O-","AB+","AB-"]),
        "previous_no_shows": prev_no_shows,
        "distance_km":       distance_km,
        "wait_days":         wait_days,
        "risk_score":        risk_score,
        "risk_level":        risk_level,
        "appointment_history": [],
    }

def transform_doctor(row: dict, index: int) -> dict:
    """
    Map incoming fields to the schema routes.py expects:
      doctor_id, doctor_name, profession
    """
    doctor_id = (
        row.get("doctor_id") or
        row.get("DoctorId") or
        row.get("id") or
        f"D{100 + index}"
    )
    doctor_name = (
        row.get("doctor_name") or
        row.get("name") or
        row.get("Name") or
        f"Doctor {doctor_id}"
    )
    profession = (
        row.get("profession") or
        row.get("specialty") or
        row.get("Specialty") or
        "General Physician"
    )
    return {
        "doctor_id":   doctor_id,
        "doctor_name": doctor_name,
        "profession":  profession,
    }

# ─── Importers ────────────────────────────────────────────────────────────────

def import_patients(db, file_path: str):
    raw = load_file(file_path)
    inserted = 0
    skipped  = 0

    for i, row in enumerate(raw):
        doc = transform_patient(row, i)
        exists = db.patients.find_one({"patient_id": doc["patient_id"]})
        if exists:
            skipped += 1
            continue
        db.patients.insert_one(doc)
        inserted += 1

    print(f"Patients  — inserted: {inserted}, skipped (already exist): {skipped}")
    print(f"Total patients in DB: {db.patients.count_documents({})}")

def import_doctors(db, file_path: str):
    raw = load_file(file_path)
    inserted = 0
    skipped  = 0

    for i, row in enumerate(raw):
        doc = transform_doctor(row, i)
        exists = db.doctors.find_one({"doctor_id": doc["doctor_id"]})
        if exists:
            skipped += 1
            continue
        db.doctors.insert_one(doc)
        inserted += 1

    print(f"Doctors   — inserted: {inserted}, skipped (already exist): {skipped}")
    print(f"Total doctors in DB: {db.doctors.count_documents({})}")

# ─── Entry point ─────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="Safe data importer for no_show_prediction DB")
    parser.add_argument("--patients", help="Path to patients CSV or JSON file")
    parser.add_argument("--doctors",  help="Path to doctors CSV or JSON file")
    args = parser.parse_args()

    if not args.patients and not args.doctors:
        parser.print_help()
        return

    db = get_db()
    print(f"Connected to: {DB_NAME}\n")

    if args.patients:
        print(f"Importing patients from: {args.patients}")
        import_patients(db, args.patients)

    if args.doctors:
        print(f"\nImporting doctors from: {args.doctors}")
        import_doctors(db, args.doctors)

    print("\nImport complete.")

if __name__ == "__main__":
    main()

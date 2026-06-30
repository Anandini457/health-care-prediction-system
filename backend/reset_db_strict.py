from database import get_db, SAMPLE_PATIENTS, SAMPLE_DOCTORS

def reset_and_seed():
    db = get_db()
    if db is None:
        print("Failed to connect to DB")
        return

    # Clear
    db.doctors.delete_many({})
    db.patients.delete_many({})
    db.appointments.delete_many({})
    db.generatedrisks.delete_many({})
    print("Collections cleared.")

    # Insert Doctors (Strictly 80 from SAMPLE_DOCTORS)
    # Ensure field names match requested: doctor_id, doctor_name, profession
    formatted_doctors = []
    for d in SAMPLE_DOCTORS:
        formatted_doctors.append({
            "doctor_id": d["doctor_id"],
            "doctor_name": d["name"],
            "profession": d["specialization"]
        })
    db.doctors.insert_many(formatted_doctors)
    print(f"Inserted {len(formatted_doctors)} doctors (D201 to D280).")

    # Insert Patients (Strictly 120 by repeating SAMPLE_PATIENTS)
    full_patients = []
    for i in range(120):
        # Pick from the 20 samples
        base_p = SAMPLE_PATIENTS[i % len(SAMPLE_PATIENTS)].copy()
        # New ID: P1001, P1002... P1120
        new_id = f"P{1001 + i}"
        base_p["patient_id"] = new_id
        # Remove _id if it was copied
        if "_id" in base_p: del base_p["_id"]
        full_patients.append(base_p)
    
    db.patients.insert_many(full_patients)
    print(f"Inserted {len(full_patients)} patients (P1001 to P1120).")

if __name__ == "__main__":
    reset_and_seed()

from fastapi import APIRouter, Depends, HTTPException
from database import get_db
import random

router = APIRouter()

def process_item(item):
    if item and "_id" in item:
        item["_id"] = str(item["_id"])
    return item

# ── Auth ──────────────────────────────────────────────────────────────────────

@router.post("/login")
def login(data: dict, db=Depends(get_db)):
    try:
        import bcrypt
        username = data.get("username")
        password = data.get("password")
        user = db.users.find_one({"username": username})
        if not user:
            return {"success": False, "message": "Invalid credentials"}
        stored = user["password"]
        try:
            valid = bcrypt.checkpw(password.encode(), stored.encode())
        except Exception:
            valid = (password == stored)
        if not valid:
            return {"success": False, "message": "Invalid credentials"}
        return {
            "success": True,
            "token": "dummy_token",
            "user": {
                "name": user.get("full_name") or user.get("name") or username,
                "role": user["role"].lower(),
                "doctor_id": user.get("doctor_id"),
                "patient_id": user.get("patient_id"),
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/register")
def register(data: dict, db=Depends(get_db)):
    try:
        import uuid, bcrypt
        username = data.get("email") or data.get("username")
        password = data.get("password")
        role     = data.get("role", "patient")
        name     = data.get("name", "")
        if not username or not password:
            raise HTTPException(status_code=400, detail="Username and password required")
        if db.users.find_one({"$or": [{"username": username}, {"email": username}]}):
            return {"success": False, "message": "User already exists"}

        hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
        user = {"username": username, "email": username, "password": hashed, "role": role, "name": name, "full_name": name}

        if role == "patient":
            patient_id = "P" + str(uuid.uuid4())[:6].upper()
            user["patient_id"] = patient_id
            # Insert into patients collection too
            db.patients.insert_one({
                "patient_id": patient_id, "name": name, "age": None,
                "gender": None, "height": None, "weight": None,
                "address": None, "blood_group": None,
                "previous_no_shows": 0, "distance_km": 5.0, "wait_days": 3,
                "risk_score": None, "risk_level": None, "appointment_history": []
            })
        elif role == "doctor":
            doctor_id = "D" + str(uuid.uuid4())[:6].upper()
            user["doctor_id"] = doctor_id
            db.doctors.insert_one({
                "doctor_id": doctor_id, "doctor_name": name, "profession": data.get("profession", "General Physician")
            })

        db.users.insert_one(user)
        return {"success": True, "message": "Account created successfully",
                "user": {"username": username, "role": role, "name": name,
                         "patient_id": user.get("patient_id"), "doctor_id": user.get("doctor_id")}}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ── Patients & Doctors ────────────────────────────────────────────────────────

@router.get("/patients")
def get_patients(db=Depends(get_db)):
    try:
        return list(db.patients.find({}, {"_id": 0}))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/doctors")
def get_doctors(db=Depends(get_db)):
    try:
        return list(db.doctors.find({}, {"_id": 0}))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ── Risk Generation ───────────────────────────────────────────────────────────

@router.post("/predict-risk")
def predict_risk(db=Depends(get_db)):
    try:
        patients = list(db.patients.find({}))
        for p in patients:
            prev  = p.get("previous_no_shows") if p.get("previous_no_shows") is not None else random.randint(0, 3)
            dist  = p.get("distance_km")        if p.get("distance_km")        is not None else random.randint(1, 20)
            wait  = p.get("wait_days")           if p.get("wait_days")           is not None else random.randint(1, 10)
            score = (prev * 2) + (dist * 0.3) + (wait * 0.5)
            level = "LOW" if score <= 5 else ("MEDIUM" if score <= 10 else "HIGH")
            db.patients.update_one(
                {"_id": p["_id"]},
                {"$set": {"previous_no_shows": prev, "distance_km": dist,
                           "wait_days": wait, "risk_score": round(score, 2), "risk_level": level}}
            )
        return {"success": True, "message": f"Risk scores updated for {len(patients)} patients"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ── Dashboards ────────────────────────────────────────────────────────────────

@router.get("/admin-dashboard")
def admin_dashboard(db=Depends(get_db)):
    try:
        patients = list(db.patients.find({}))
        doctors  = list(db.doctors.find({}))
        total_p  = len(patients)
        total_d  = len(doctors)

        high   = sum(1 for p in patients if p.get("risk_level") == "HIGH")
        medium = sum(1 for p in patients if p.get("risk_level") == "MEDIUM")
        low    = sum(1 for p in patients if p.get("risk_level") == "LOW")

        total_no_shows = sum(p.get("previous_no_shows", 0) for p in patients)
        no_show_rate   = round((total_no_shows / (total_p * 3)) * 100, 1) if total_p > 0 else 0

        # Department performance — fixed: use len() not list.count()
        dept_totals = {}
        dept_counts = {}
        for d in doctors:
            dept = d.get("profession", "General")
            dept_totals[dept] = dept_totals.get(dept, 0) + random.randint(70, 95)
            dept_counts[dept] = dept_counts.get(dept, 0) + 1

        dept_performance = [
            {"name": dept, "value": dept_totals[dept] // dept_counts[dept]}
            for dept in dept_totals
        ]

        return {
            "stats": {
                "total_patients": total_p,
                "total_doctors":  total_d,
                "no_show_rate":   no_show_rate,
                "high_risk":      high,
                "medium_risk":    medium,
                "low_risk":       low,
                "utilization":    83,
            },
            "risk_distribution": [
                {"name": "High",   "value": high},
                {"name": "Medium", "value": medium},
                {"name": "Low",    "value": low},
            ],
            "department_performance": dept_performance,
            "no_show_trend": [
                {"name": d, "value": random.randint(5, 20)}
                for d in ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
            ],
            "patients": list(db.patients.find({}, {"_id": 0})),
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/doctor-dashboard")
def doctor_dashboard(db=Depends(get_db)):
    try:
        patients = list(db.patients.find({}))
        doctors  = list(db.doctors.find({}))
        if not doctors:
            return []
        results = []
        for p in patients:
            doc = random.choice(doctors)
            results.append({
                "patient_name":     p.get("name", "Unknown"),
                "patient_id":       p.get("patient_id", ""),
                "risk_level":       p.get("risk_level", "LOW"),
                "risk_score":       p.get("risk_score", 0),
                "previous_no_shows": p.get("previous_no_shows", 0),
                "distance_km":      p.get("distance_km", 0),
                "wait_days":        p.get("wait_days", 0),
                "doctor_name":      doc.get("doctor_name", ""),
                "appointment_time": f"{random.randint(9,16):02d}:00",
            })
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/dashboard-stats")
def dashboard_stats(db=Depends(get_db)):
    try:
        patients      = list(db.patients.find({}))
        doctors_count = db.doctors.count_documents({})
        total_p       = len(patients)
        high   = sum(1 for p in patients if p.get("risk_level") == "HIGH")
        medium = sum(1 for p in patients if p.get("risk_level") == "MEDIUM")
        low    = sum(1 for p in patients if p.get("risk_level") == "LOW")
        total_no_shows = sum(p.get("previous_no_shows", 0) for p in patients)
        no_show_pct    = round((total_no_shows / (total_p * 5)) * 100, 1) if total_p > 0 else 0
        return {
            "total_patients": total_p,
            "total_doctors":  doctors_count,
            "risk_counts":    {"high": high, "medium": medium, "low": low},
            "no_show_percentage": no_show_pct,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/patient-portal/{patient_id}")
def patient_portal(patient_id: str, db=Depends(get_db)):
    try:
        patient = db.patients.find_one({"patient_id": patient_id})
        if not patient:
            raise HTTPException(status_code=404, detail="Patient not found")
        return process_item(patient)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/patient-portal/{patient_id}")
def update_patient(patient_id: str, data: dict, db=Depends(get_db)):
    try:
        data.pop("_id", None)
        db.patients.update_one({"patient_id": patient_id}, {"$set": data})
        return {"success": True}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ── Doctor-specific ──────────────────────────────────────────────────────────

@router.get("/doctor/patients")
def get_doctor_patients(doctor_id: str, db=Depends(get_db)):
    try:
        # Build doctor lookup map
        doctors_map = {d["doctor_id"]: d["doctor_name"] for d in db.doctors.find({}, {"doctor_id": 1, "doctor_name": 1})}
        patients = list(db.patients.find({"doctor_id": doctor_id}, {"_id": 0}))
        for p in patients:
            p["doctor_name"] = doctors_map.get(p.get("doctor_id", ""), "Unknown")
        return patients
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ── Patient appointments ──────────────────────────────────────────────────────

@router.get("/patient/appointments")
def get_patient_appointments(patient_id: str, db=Depends(get_db)):
    try:
        all_appts = list(db.appointments.find({"patient_id": patient_id}, {"_id": 0}))
        return {
            "upcoming": [a for a in all_appts if a.get("status") == "upcoming"],
            "history":  [a for a in all_appts if a.get("status") in ("completed", "cancelled")],
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ── Admin-specific ────────────────────────────────────────────────────────────

@router.get("/admin/doctors")
def get_all_doctors(db=Depends(get_db)):
    try:
        return list(db.doctors.find({}, {"_id": 0}))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
# ── Misc ──────────────────────────────────────────────────────────────────────

@router.get("/api/locations")
def get_locations():
    return [
        {"id": "loc_1", "name": "Main Clinic"},
        {"id": "loc_2", "name": "North Branch"},
        {"id": "loc_3", "name": "South Branch"},
    ]

@router.get("/health")
def health():
    return {"status": "ok"}

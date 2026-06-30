from pymongo import MongoClient
db = MongoClient('mongodb://localhost:27017/')['no_show_prediction']

doctors  = list(db.doctors.find({}, {"doctor_id": 1}))
patients = list(db.patients.find({}, {"_id": 1, "patient_id": 1}))

for i, p in enumerate(patients):
    doc_id = doctors[i % len(doctors)]["doctor_id"]
    db.patients.update_one({"_id": p["_id"]}, {"$set": {"doctor_id": doc_id}})

# Link demo doctor user to D1001
db.users.update_one({"username": "doctor"}, {"$set": {"doctor_id": "D1001"}})

p = db.patients.find_one({})
print("patient doctor_id:", p.get("doctor_id"))
u = db.users.find_one({"username": "doctor"})
print("doctor user doctor_id:", u.get("doctor_id"))
print("patients assigned to D1001:", db.patients.count_documents({"doctor_id": "D1001"}))
print("Done.")

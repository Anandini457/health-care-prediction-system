from pymongo import MongoClient
db = MongoClient('mongodb://localhost:27017/')['no_show_prediction']

doctors  = list(db.doctors.find({}, {"doctor_id": 1}))
patients = list(db.patients.find({}, {"_id": 1}))

op = "$set"
for i, p in enumerate(patients):
    doc_id = doctors[i % len(doctors)]["doctor_id"]
    db.patients.update_one({"_id": p["_id"]}, {op: {"doctor_id": doc_id}})

total = db.patients.count_documents({"doctor_id": {"$exists": True}})
d1001 = db.patients.count_documents({"doctor_id": "D1001"})
print(f"Patients with doctor_id: {total}/120")
print(f"D1001 patient count: {d1001}")

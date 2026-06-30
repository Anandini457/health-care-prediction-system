from database import get_db
db = get_db()
for p in db.patients.find().limit(5):
    print(p)
for p in db.patients.find().skip(115):
    print(p)

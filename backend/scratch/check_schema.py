from database import get_db
db = get_db()
p = db.patients.find_one()
print(p)

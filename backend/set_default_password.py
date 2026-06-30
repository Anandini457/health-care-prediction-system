import bcrypt
from pymongo import MongoClient

# Connect to MongoDB
db = MongoClient('mongodb://localhost:27017/')['no_show_prediction']

# Hash the default password
hashed = bcrypt.hashpw('123456'.encode(), bcrypt.gensalt()).decode()

# Update all users with the default password
result = db.users.update_many({}, {"$set": {"password": hashed}})

print(f"✓ Updated {result.modified_count} users with default password '123456'")

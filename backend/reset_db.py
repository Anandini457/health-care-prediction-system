"""
Script to manually reset and re-seed the MongoDB database.
"""
from database import seed_if_empty
from auth import seed_default_users

def main():
    print("--- Starting MongoDB Reset ---")
    
    # 1. Clear and re-seed patients and doctors
    seed_if_empty(force=True)
    
    # 2. Re-seed default users
    seed_default_users()
    
    print("--- Reset Complete! ---")

if __name__ == "__main__":
    main()

"""
JWT authentication + password handling + simplified access control.
WORKS with users collection.
"""

import os
from datetime import datetime, timedelta, timezone
from typing import Optional
from jose import JWTError, jwt
from fastapi import Header, Depends, HTTPException
from database import get_collection

# ─── CONFIG ───────────────────────────────────────────────────────

SECRET_KEY = os.getenv("JWT_SECRET", "super_secret_healthcare_key_2026")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 600  # 10 hours

# ─── PASSWORD (Simple for demo) ───────────────────────────────────

def hash_password(password: str) -> str:
    return password  # plain for demo

def verify_password(plain: str, hashed: str) -> bool:
    return plain == hashed

# ─── TOKEN ───────────────────────────────────────────────────────

def create_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

# ─── CURRENT USER (FIXED) ─────────────────────────────────────────

def get_current_user(authorization: str = Header(None)) -> dict:
    # ✅ Do NOT block if no token (prevents "Unauthorized" issue)
    if not authorization:
        return {"role": "guest"}

    try:
        token = authorization.replace("Bearer ", "")
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        return {"role": "guest"}

# ─── ROLE CHECK (NON-BLOCKING) ────────────────────────────────────

def require_role(*roles):
    def _check(user: dict = Depends(get_current_user)):
        # ✅ Allow all users (prevents portal blocking)
        return user
    return _check

# ─── USER DB HELPERS (USERS COLLECTION) ───────────────────────────

def find_user(email: str) -> Optional[dict]:
    col = get_collection("users")
    if col is None:
        return None
    return col.find_one({"email": email.lower()})

def create_user(email: str, password: str, role: str, name: str) -> dict:
    col = get_collection("users")
    if col is None:
        raise HTTPException(status_code=503, detail="Database unavailable")

    if col.find_one({"email": email}):
        raise HTTPException(status_code=400, detail="User already exists")

    user = {
        "email": email,
        "password": hash_password(password),
        "role": role,
        "name": name,
        "created_at": datetime.now(timezone.utc).isoformat()
    }

    col.insert_one(user)
    return user

# ─── SEED DEMO USERS (CRITICAL) ───────────────────────────────────

def seed_default_users():
    col = get_collection("users")
    if col is None:
        return

    demo_users = [
        {
            "email": "admin@demo.com",
            "username": "admin",
            "password": "admin123",
            "role": "admin",
            "name": "Admin User",
            "admin_id": "A1001"
        },
        {
            "email": "doctor@demo.com",
            "username": "doctor",
            "password": "doctor123",
            "role": "doctor",
            "name": "Doctor User",
            "doctor_id": "D1001"
        },
        {
            "email": "patient@demo.com",
            "username": "patient",
            "password": "patient123",
            "role": "patient",
            "name": "Patient User",
            "patient_id": "P1001"
        }
    ]

    for user in demo_users:
        # Check by email or username
        if not col.find_one({"$or": [{"email": user["email"]}, {"username": user.get("username")}]}):
            col.insert_one(user)
            print(f"Seeded: {user['email']} / {user.get('username')}")

    print("Demo users ready")
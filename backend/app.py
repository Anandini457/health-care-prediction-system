from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from database import seed_if_empty
from auth import seed_default_users
from routes import router

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Run startup tasks."""
    print("[Server] Connecting to MongoDB (no_show_prediction)...")
    # seed_if_empty()       # disabled — using imported dataset
    # seed_default_users()  # disabled — users already in DB
    print("[Server] Backend running")
    yield
    print("[Server] Backend shutting down.")

app = FastAPI(
    title="HealthSchedule AI",
    description="Full-stack patient no-show prediction.",
    version="3.0.0",
    lifespan=lifespan,
)

# ─── Middleware ──────────────────────────────────────────────────────────────

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5174",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def log_requests(request, call_next):
    path = request.url.path
    if "/patients" in path:
        print("[API] Fetching patients")
    response = await call_next(request)
    return response

app.include_router(router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="127.0.0.1", port=5000, reload=True)

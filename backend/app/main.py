from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .config import PROJECT_ROOT, settings
from .database import Base, SessionLocal, engine
from .routers import ai_learn_admin, auth_profile, lifestyle_records, trackers
from .seed import seed_database

app = FastAPI(title=settings.APP_NAME, version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)
    # Safe lightweight migration for existing SQLite/PostgreSQL databases
    from sqlalchemy import text
    with engine.begin() as conn:
        for col_sql in [
            "ALTER TABLE health_profiles ADD COLUMN age INTEGER",
            "ALTER TABLE health_profiles ADD COLUMN weight_kg FLOAT",
        ]:
            try:
                conn.execute(text(col_sql))
            except Exception:
                pass
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()


@app.get("/api/health")
def health_check():
    return {"status": "ok", "app": settings.APP_NAME, "free_for_everyone": True}


app.include_router(auth_profile.router)
app.include_router(trackers.router)
app.include_router(lifestyle_records.router)
app.include_router(ai_learn_admin.router)

FRONTEND_DIR = PROJECT_ROOT / "frontend"
if FRONTEND_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")

    @app.get("/")
    def serve_index():
        return FileResponse(str(FRONTEND_DIR / "index.html"))


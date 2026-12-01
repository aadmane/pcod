import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
PROJECT_ROOT = BASE_DIR.parent
load_dotenv(BASE_DIR / ".env")


class Settings:
    APP_NAME: str = os.getenv("APP_NAME", "PCOS CARE+ AI")
    SECRET_KEY: str = os.getenv("SECRET_KEY", "pcos-care-plus-ai-dev-secret-key-2026")
    DATABASE_URL: str = os.getenv("DATABASE_URL", f"sqlite:///{(BASE_DIR / 'pcos_care.db').as_posix()}")
    STORAGE_DIR: Path = Path(os.getenv("STORAGE_DIR", str(BASE_DIR / "storage" / "records")))
    TOKEN_EXPIRY_SECONDS: int = 60 * 60 * 24 * 7  # 7 days
    RESET_TOKEN_EXPIRY_SECONDS: int = 60 * 30  # 30 minutes


settings = Settings()
settings.STORAGE_DIR.mkdir(parents=True, exist_ok=True)


import os
from pydantic_settings import BaseSettings  # ← Correction ici (au lieu de pydantic)
from datetime import datetime

class Settings(BaseSettings):
    APP_NAME: str = "FidélityIQ - Customer Intelligence Platform"
    VERSION: str = "3.0 Enterprise"
    DEBUG: bool = True
    SECRET_KEY: str = os.getenv("SECRET_KEY", "super-secret-key-2026")
    DATABASE_URL: str = "sqlite:///fidelisation.db"
    UPLOAD_FOLDER: str = "uploads"
    MAX_UPLOAD_SIZE: int = 50 * 1024 * 1024  # 50MB
    
    # Paramètres ML
    DEFAULT_CLUSTERS: int = 5
    CHURN_THRESHOLD: float = 0.5
    VIP_RFM_THRESHOLD: int = 13

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()

# Création du dossier uploads
os.makedirs(settings.UPLOAD_FOLDER, exist_ok=True)
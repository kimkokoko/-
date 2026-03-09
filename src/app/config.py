from pydantic import BaseModel
import os


class Settings(BaseModel):
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./legal_rag.db")
    data_root: str = os.getenv("DATA_ROOT", "./data")
    api_prefix: str = os.getenv("API_PREFIX", "/api/v1")


settings = Settings()

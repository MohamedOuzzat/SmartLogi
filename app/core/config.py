from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    DATABASE_URL: str
    UPLOAD_DIR: str = "uploads/preuves"
    MAX_PROOF_SIZE_MB: int = 5
    LOG_LEVEL: str = "INFO"


settings = Settings()
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")
    jwt_expire_minutes: int = 60
    jwt_algorithm: str = "HS256"
    jwt_secret_key: str
    DATABASE_URL: str
    UPLOAD_DIR: str = "uploads/preuves"
    MAX_PROOF_SIZE_MB: int = 5
    LOG_LEVEL: str = "INFO"
    GROQ_API_KEY: str = ""
    GROQ_MODEL: str = "openai/gpt-oss-20b"
    GROQ_TIMEOUT_SECONDS: int = 15


settings = Settings()
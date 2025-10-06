from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DB_URL: str = "postgresql+asyncpg://postgres:nicho1107@localhost:5432/lmnotes"
    
    class Config:
        env_file = ".env"

settings = Settings()
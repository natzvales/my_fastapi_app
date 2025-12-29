from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str
    JWT_SECRET: str
    JWT_REFRESH_SECRET: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int
    REFRESH_TOKEN_EXPIRE_DAYS: int
    EMAIL_FROM: str
    INPUT_DIR: str
    RESULT_DIR: str
    OUTPUT_DIR: str
    
    class Config:
        env_file = ".env"


settings = Settings()
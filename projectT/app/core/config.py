from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str
    JWT_SECRET: str
    S3_ENDPOINT: str
    S3_BUCKET: str
    RECAPTCHA_KEY: str
    PRIVACY_CONTACT_PEPPER: str | None = None
    
    # Optional admin seed for dev/testing
    ADMIN_EMAIL: str | None = None
    ADMIN_PASSWORD: str | None = None

    class Config:
        env_file = ".env"


settings = Settings()

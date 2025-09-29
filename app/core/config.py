from pydantic_settings import BaseSettings
from urllib.parse import quote_plus
import secrets
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):

    FERNET_KEY: str  # base64 urlsafe key

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    DB_HOST: str = "localhost"
    DB_PORT: str = "3307"
    DB_USER: str = "Asiria"
    DB_PASS: str = quote_plus("Chilled@Bar")  # → Chilled%40Bar
    DB_NAME: str = "iseras_db"

    JWT_SECRET_KEY: str = secrets.token_urlsafe(32)
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    @property
    def SQLALCHEMY_DATABASE_URI(self):
        return f"mysql+mysqlconnector://{self.DB_USER}:{self.DB_PASS}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

settings = Settings()


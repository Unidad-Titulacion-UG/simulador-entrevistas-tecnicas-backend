from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    APP_NAME: str = "Simulador de Entrevistas Técnicas de Programación"
    APP_VERSION: str = "1.0.0"
    APP_DESCRIPTION: str = (
        "API REST para la simulación de entrevistas técnicas de programación."
    )

    DATABASE_URL: str
    FRONTEND_URL: str
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int
    GMAIL_SENDER: str
    GMAIL_SENDER_NAME: str
    GMAIL_CLIENT_ID: str = ""
    GMAIL_CLIENT_SECRET: str = ""
    GMAIL_REFRESH_TOKEN: str = ""
    GMAIL_TOKEN_URI: str = "https://oauth2.googleapis.com/token"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

settings = Settings()

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    DATABASE_URL: str
    TELEGRAM_BOT_TOKEN: str = ""
    TELEGRAM_ADMIN_CHAT_ID: int = 0
    FRONTEND_ORIGIN: str = "http://localhost:5173"
    # "polling" for local dev, "webhook" for production
    BOT_MODE: str = "polling"
    WEBHOOK_BASE_URL: str = ""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()

from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "AI Document Reader"
    environment: str = "development"

    database_url: str

    supabase_url: str
    supabase_key: str

    gemini_api_key: str

    frontend_url: str = "http://localhost:5173"

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )

settings = Settings()
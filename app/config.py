from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    openai_api_key: str
    openai_base_url: str = "https://api.openai.com/v1"
    realtime_agent_model: str = "gpt-realtime-2"
    realtime_translate_model: str = "gpt-realtime-translate"
    realtime_transcribe_model: str = "gpt-realtime-whisper"
    voice: str = "alloy"
    app_env: str = "local"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()

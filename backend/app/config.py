from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    APP_NAME: str = "ATENEA 2.0"
    APP_VERSION: str = "2.0.0"

    OLLAMA_URL: str = "http://127.0.0.1:11434"
    OLLAMA_MODEL: str = "qwen3.5:4b"

    TEMPERATURE: float = 0.0
    MAX_TOKENS: int = 256
    CONTEXT_WINDOW: int = 4096
    REQUEST_TIMEOUT: int = 120

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8"
    )


settings = Settings()
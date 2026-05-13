from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    openai_api_key: str = "sk-placeholder"
    openai_base_url: str = "https://api.deepseek.com"
    openai_model: str = "deepseek-chat"
    database_url: str = "sqlite+aiosqlite:///./data/turtle_soup.db"
    max_questions: int = 30
    max_context_rounds: int = 10
    hint_after_stuck: int = 3

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()

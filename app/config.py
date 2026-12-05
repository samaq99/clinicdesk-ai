from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import SecretStr

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    postgres_db: str
    postgres_user: str
    postgres_password: str
    db_host: str = "localhost"
    db_port: int = 5432
    jwt_secret: str
    token_minutes: int = 30
    openrouter_api_key: SecretStr
    llm_model: str = "nvidia/nemotron-3.5-lightning:free"

    @property
    def database_url(self)->str:
        return f"postgresql://{self.postgres_user}:{self.postgres_password}@{self.db_host}:{self.db_port}/{self.postgres_db}"

settings = Settings()
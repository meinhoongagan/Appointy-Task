from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    app_name: str = Field(default="Appointy URL Shortener")
    debug: bool = Field(default=True)

    # Security / Auth
    jwt_secret_key: str = Field(default="supersecretkey-change-me")
    jwt_algorithm: str = Field(default="HS256")
    access_token_expire_minutes: int = Field(default=60 * 24)

    # Database
    database_url: str = Field(default="sqlite:///./app.db")

    # Cache
    redis_url: str = Field(default="redis://localhost:6379/0")

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()

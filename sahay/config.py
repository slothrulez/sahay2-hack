from functools import lru_cache

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    app_name: str = "SAHAY AI"
    app_version: str = "2.0.0"
    environment: str = "production"
    openai_api_key: SecretStr = SecretStr("")
    openai_model: str = "gpt-5.4-mini"
    openai_timeout_seconds: float = Field(default=18.0, ge=1.0, le=25.0)
    openai_max_output_tokens: int = Field(default=260, ge=80, le=1000)
    sarvam_tool_token: SecretStr = SecretStr("")
    sarvam_api_key: SecretStr = SecretStr("")
    sarvam_org_id: str = ""
    sarvam_workspace_id: str = ""
    sarvam_app_id: str = ""
    max_inflight_requests: int = Field(default=8, ge=1, le=128)
    max_requests_per_call: int = Field(default=24, ge=1, le=1000)
    max_question_chars: int = Field(default=1200, ge=20, le=5000)
    max_transcript_chars: int = Field(default=8000, ge=0, le=20000)
    request_queue_wait_seconds: float = Field(default=0.15, ge=0.0, le=2.0)
    log_level: str = "INFO"

    @field_validator("openai_api_key", "sarvam_tool_token", "sarvam_api_key")
    @classmethod
    def trim_secrets(cls, value: SecretStr) -> SecretStr:
        return SecretStr(value.get_secret_value().strip())

    @property
    def is_ready(self) -> bool:
        return bool(
            self.openai_api_key.get_secret_value()
            and self.sarvam_tool_token.get_secret_value()
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()

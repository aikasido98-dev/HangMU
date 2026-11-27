"""Infrastructure settings from the environment (P-L §L.4).

Only infrastructure and secrets live here; business parameters come from docs/config/registry.yaml.
Missing required keys stop the process at start-up.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

AppEnv = Literal["local", "ci", "staging", "production"]
_REPO_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    # Empty variables (`KEY=` in .env.example) mean "not set".
    model_config = SettingsConfigDict(
        env_file=None, extra="ignore", frozen=True, env_ignore_empty=True
    )

    app_env: AppEnv
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    # docs/config in the repo; the container image copies it and sets CONFIG_DIR
    config_dir: Path = _REPO_ROOT / "docs" / "config"
    # postgresql+psycopg://user:password@host:port/db — secret, from the environment only
    database_url: SecretStr | None = None
    # redis://[:password@]host:port/db — rate limits, cache, Pub/Sub (spec 03 §3.9)
    redis_url: SecretStr | None = None
    # one Redis command; past it the limiter skips Redis for a few seconds (app.core.ratelimit)
    redis_timeout_seconds: float = 0.25
    # "kid:base64secret,kid:base64secret": the first signs new cursors (P-F HM-API-209)
    cursor_keys: SecretStr | None = None
    # Personal fields (spec 10 §10.7): "kid:base64(32 bytes),…", the first encrypts
    field_encryption_keys: SecretStr | None = None
    # HMAC of phone numbers (≥ 32 chars, never rotated: lookups and ban-evasion hashes depend on it)
    phone_hmac_key: SecretStr | None = None
    # HMAC pepper of OTP codes (≥ 32 chars, P-L §L.4)
    otp_hash_pepper: SecretStr | None = None
    # SMS aggregators (P-L §L.4): "sink" is the test hook of spec 30 §30.3 at SMS_SINK_URL
    sms_provider: Literal["sink"] | None = None
    sms_sink_url: str | None = None
    # ES256 private key (PEM, P-256) and its kid for access tokens (P-L §L.4)
    auth_signing_key_file: Path | None = None
    auth_signing_key_id: str | None = None
    # Shared with the admin BFF only (19 S3, DEC-067 item 3); local and ci get a random one
    admin_bff_key: SecretStr | None = None
    # WebAuthn relying party of the admin portal (DEC-067 item 4): its host name and exact origin
    admin_rp_id: str | None = None
    admin_origin: str | None = None
    # OTel Collector base URL (OTLP/HTTP); unset: spans stay in the process (spec 03 §3.11)
    otel_exporter_otlp_endpoint: str | None = None
    otel_service_name: str | None = None
    # Sentry SaaS is outside Viet Nam: leave unset on real data until the DPIA (20_PRIV, ASM-036)
    sentry_dsn: SecretStr | None = None

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()  # values come from the environment

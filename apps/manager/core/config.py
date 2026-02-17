# /apps/manager/core/config.py

import os
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional
import re

class Settings(BaseSettings):
    """
    Centralized configuration management for the Manager service.
    Uses Pydantic to load environment variables, providing strong typing and validation.
    Addresses Hurdle #37 by defining defaults or marking as optional.
    """
    model_config = SettingsConfigDict(
        env_file=os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../.env"),
        env_file_encoding='utf-8',
        extra="ignore"  # Ignore unknown env vars to prevent crashes
    )

    MODE: str = "DEV"
    LOG_LEVEL: str = "INFO"
    DOMAIN_NAME: str = "localhost" # Default for DEV (e.g., Cloudflared tunnel)

    # Telegram
    TG_API_ID: int = 1234567 # Placeholder for Pydantic parsing
    TG_API_HASH: str = "your_telegram_api_hash"
    TG_BOT_TOKEN: str = "your_telegram_bot_token"
    TG_OWNER_ID: int = 123456789

    # Databases (Set in .env with real cloud URLs for DEV)
    MONGO_URL: str = "mongodb+srv://user:pass@cluster.mongodb.net/shadow_dev?appName=shadow_systems"
    REDIS_URL: str = "rediss://default:pass@url.upstash.io:6379"

    # Security - Standardizing on ADMIN_SECRET for all API/Admin panel access
    JWT_SECRET: str = "dev_jwt_secret_placeholder_change_me_in_prod"
    ADMIN_SECRET: str = "dev_admin_secret_placeholder" # This will be used for API access now
    SECURE_LINK_SECRET: str = "dev_secure_link_secret_for_nginx"

def get_masked_url(url: str) -> str:
    """
    Masks the password in a connection URL for safe logging.
    e.g., 'mongodb://user:pass@host/db' -> 'mongodb://user:***@host/db'
    """
    if not url:
        return ""
    return re.sub(r":([^/]+?)@", ":***@", url, 1)


# Initialize settings
settings = Settings()
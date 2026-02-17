# /apps/shared/config.py

import os
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional

class Settings(BaseSettings):
    """
    Centralized configuration management for the Shadow Systems.
    Loaded from the root .env file.
    """
    model_config = SettingsConfigDict(
        # Updated path to look for .env file at the project root
        env_file=os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../.env"),
        env_file_encoding='utf-8',
        extra="ignore"  
    )

    MODE: str = "DEV"
    LOG_LEVEL: str = "INFO"
    DOMAIN_NAME: str = "localhost"

    # Telegram (Common for all bots/services that interact with TG)
    TG_API_ID: int = 1234567 
    TG_API_HASH: str = "your_telegram_api_hash"
    TG_BOT_TOKEN: str = "your_telegram_bot_token" # Primarily for Manager Bot
    TG_OWNER_ID: int = 123456789 # Your personal TG User ID

    # Databases (Cloud-Native for DEV)
    MONGO_URL: str = "mongodb+srv://user:pass@cluster.mongodb.net/shadow_dev?appName=shadow_systems"
    REDIS_URL: str = "rediss://default:pass@url.upstash.io:6379"

    # Security (Common for API endpoints and internal validation)
    JWT_SECRET: str = "dev_jwt_secret_placeholder_change_me_in_prod"
    ADMIN_SECRET: str = "dev_admin_secret_placeholder" # Used for all API/Admin panel access
    SECURE_LINK_SECRET: str = "dev_secure_link_secret_for_nginx" # Common with Nginx for stream links


# Initialize settings globally for easy import
settings = Settings()
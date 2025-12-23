import os
from dataclasses import dataclass
from dotenv import find_dotenv, load_dotenv

# Load environment variables
load_dotenv(find_dotenv())

@dataclass
class BotConfig:
    """Configuration for Telegram bot"""
    token: str
    max_file_size: int = 10 * 1024 * 1024  # 10MB
    allowed_file_types: list[str] = None
    
    def __post_init__(self):
        if self.allowed_file_types is None:
            self.allowed_file_types = ['.pdf', '.txt', '.doc', '.docx']

@dataclass
class AppConfig:
    """Application configuration"""
    bot: BotConfig
    temp_dir: str = "temp"
    requisites_file: str = "requisites.pdf"

def load_config() -> AppConfig:
    """Load application configuration from environment"""
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        raise ValueError("TELEGRAM_BOT_TOKEN environment variable is required")
    
    bot_config = BotConfig(token=token)
    return AppConfig(bot=bot_config) 
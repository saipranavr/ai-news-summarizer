"""
Configuration settings for the AI News Summarizer.
"""
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings."""
    
    # API Keys
    OPENAI_API_KEY: str
    NEWS_API_KEY: str
    
    # LLM Configuration
    LLM_MODEL: str = "gpt-3.5-turbo"
    TEMPERATURE: float = 0.3
    MAX_TOKENS: int = 500
    
    # Database
    DATABASE_URL: str = "sqlite:///./news_summarizer.db"
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    ENABLE_CACHE: bool = False
    
    # API Configuration
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    
    # News Settings
    NEWS_CATEGORIES: str = "technology,business,science,health"
    MAX_ARTICLES_PER_FETCH: int = 50
    REFRESH_INTERVAL_MINUTES: int = 60
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "logs/app.log"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()

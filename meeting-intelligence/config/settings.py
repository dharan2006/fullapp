import os
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field, SecretStr
from typing import Optional
from dotenv import load_dotenv

load_dotenv()


class Settings(BaseSettings):
    # App Settings
    APP_NAME: str = "Pi One Intelligence"
    APP_ENV: str = Field(default="development", description="development, staging, or production")
    API_V1_STR: str = "/api/v1"
    SECRET_KEY: SecretStr = Field(default="dev-secret-key-change-in-production", description="Secret key for JWT generation")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 8  # 8 days
    LOG_LEVEL: str = "INFO"
    CHUNK_MINUTES: int = 5
    DEBUG: bool = Field(default=False, description="Enable debug mode")
    
    # File Paths
    OUTPUT_DIR: str = "data/outputs"
    REPORTS_DIR: str = "data/reports"
    UPLOAD_DIR: str = "data/uploads"
    MAX_UPLOAD_SIZE_MB: int = 10
    
    # Database - PostgreSQL (for production)
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "password"
    POSTGRES_SERVER: str = "localhost"
    POSTGRES_PORT: str = "5432"
    POSTGRES_DB: str = "meeting_intelligence"
    
    @property
    def SQLALCHEMY_DATABASE_URI(self) -> str:
        return f"postgresql://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_SERVER}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
    
    # Neo4j (Optional Graph Database)
    NEO4J_URI: str = "bolt://localhost:7687"
    NEO4J_USER: str = "neo4j"
    NEO4J_PASSWORD: str = "password"
    NEO4J_ENABLED: bool = False  # Disable by default, enable if Neo4j is available
    
    # AI / LLM
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "llama3:latest"
    LLM_MAX_RETRIES: int = 2
    LLM_TIMEOUT: int = 120  # seconds
    
    # Redis & Celery
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    
    @property
    def CELERY_BROKER_URL(self) -> str:
        return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"
        
    @property
    def CELERY_RESULT_BACKEND(self) -> str:
        return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"

    # OAuth - Zoom
    ZOOM_CLIENT_ID: Optional[str] = None
    ZOOM_CLIENT_SECRET: Optional[str] = None
    ZOOM_REDIRECT_URI: Optional[str] = None

    # OAuth - Google
    GOOGLE_CLIENT_ID: Optional[str] = None
    GOOGLE_CLIENT_SECRET: Optional[str] = None
    GOOGLE_REDIRECT_URI: Optional[str] = None
    
    # OAuth - Teams
    TEAMS_CLIENT_ID: Optional[str] = None
    TEAMS_CLIENT_SECRET: Optional[str] = None
    TEAMS_REDIRECT_URI: Optional[str] = None
    
    # Email (SMTP)
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USER: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    SMTP_FROM_NAME: str = "Pi One Intelligence"
    SMTP_TLS: bool = True

    # Frontend
    FRONTEND_URL: str = "http://localhost:5174"
    
    # CORS
    CORS_ORIGINS: str = ""  # Comma-separated additional origins
    
    # Rate Limiting
    RATE_LIMIT_REQUESTS: int = 100  # per minute
    RATE_LIMIT_ENABLED: bool = True

    # Logging
    LOG_FORMAT: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    LOG_FILE: Optional[str] = None  # Set to enable file logging

    model_config = SettingsConfigDict(
        env_file=".env", 
        env_file_encoding="utf-8", 
        extra="ignore", 
        case_sensitive=True
    )

    def is_production(self) -> bool:
        return self.APP_ENV == "production"
    
    def is_development(self) -> bool:
        return self.APP_ENV == "development"


# Create settings instance
settings = Settings()

# Validate critical settings in production
if settings.is_production():
    if settings.SECRET_KEY.get_secret_value() == "dev-secret-key-change-in-production":
        import warnings
        warnings.warn("⚠️ Using default SECRET_KEY in production! Please set a secure key.")

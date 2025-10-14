"""
Configuration management for the application.
Sử dụng Pydantic Settings để load từ environment variables.
"""

from pydantic_settings import BaseSettings
from pydantic import Field
from typing import List
from functools import lru_cache

class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.
    Pydantic sẽ tự động đọc từ .env file.
    """
    
    # Application basic settings
    APP_NAME: str = "Vietnamese RAG Chatbot"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    ENVIRONMENT: str = "development"

    # Server configuration
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    # Security settings
    # IMPORTANT: Phải set SECRET_KEY trong .env file
    SECRET_KEY: str = Field(..., env="SECRET_KEY")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # Database configuration
    # SQLite by default, có thể thay bằng PostgreSQL
    DATABASE_URL: str = "sqlite:///./chatbot.db"

    # External API Keys
    GEMINI_API_KEY: str = Field(..., env="GEMINI_API_KEY", description="Gemini API key for AI generation")
    SERPAPI_API_KEY: str = Field(default="", env="SERPAPI_API_KEY", description="SerpAPI key for internet search (optional)")
    # Vector Database configuration
    VECTOR_DB_PATH: str = "./vector.db"
    EMBEDDING_MODEL: str = "keepitreal/vietnamese-sbert"
    EMBEDDING_DIMENSION: int = 768
    CHUNK_SIZE: int = 500
    CHUNK_OVERLAP: int = 50
    
    # CORS configuration
    # Có thể là string với dấu phẩy ngăn cách: "http://localhost:3000,http://localhost:3001"
    CORS_ORIGINS: str = "http://localhost:3000"

    @property
    def cors_origins_list(self) -> List[str]:
        """
        Convert CORS_ORIGINS string to list.
        Ví dụ: "http://localhost:3000,http://example.com" -> ["http://localhost:3000", "http://example.com"]
        """
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",")]

    # Logging configuration
    LOG_LEVEL: str = "INFO"  # DEBUG, INFO, WARNING, ERROR, CRITICAL
    LOG_FILE: str = "logs/app.log"
    
    # Rate Limiting (nới lỏng hơn trong development)
    RATE_LIMIT_PER_MINUTE: int = 60
    
    # Development helpers
    ENABLE_SWAGGER_UI: bool = True  # Bật Swagger UI
    ENABLE_REDOC: bool = True  # Bật ReDoc
    ENABLE_DOCS: bool = True  # Bật API documentation
    
    # LangGraph Agent configuration
    MAX_ITERATIONS: int = 3  # Maximum retry iterations cho agent
    MAX_CONVERSATION_HISTORY: int = 10  # Số lượng messages lưu trong context
    
    class Config:
        """
        Pydantic configuration.
        - env_file: Đọc từ .env file
        - case_sensitive: Các biến env phải match chính xác tên (APP_NAME, không phải app_name)
        """
        env_file = ".env"
        case_sensitive = True
        
@lru_cache()
def get_settings() -> Settings:
    """
    Get cached settings instance.
    Sử dụng lru_cache để tạo singleton pattern - chỉ load settings 1 lần.
    
    Usage:
        from app.config import get_settings
        settings = get_settings()
        print(settings.APP_NAME)
    """
    return Settings()


# Global settings instance để import trực tiếp
settings = get_settings()
"""Configuration management for the README Agent."""

import os
from typing import Optional
from pydantic import BaseModel


class Settings(BaseModel):
    """Application settings loaded from environment variables."""
    
    # GitHub Configuration
    github_token: str
    github_webhook_secret: Optional[str] = None
    
    # Groq API Configuration
    groq_api_key: str
    
    # Server Configuration
    host: str = "0.0.0.0"
    port: int = 8000
    debug: bool = True
    
    # Repository Configuration
    default_repo_owner: Optional[str] = None
    default_repo_name: Optional[str] = None
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance - load from environment
settings = Settings(
    github_token=os.getenv("GITHUB_TOKEN", ""),
    github_webhook_secret=os.getenv("GITHUB_WEBHOOK_SECRET"),
    groq_api_key=os.getenv("GROQ_API_KEY", ""),
    host=os.getenv("HOST", "0.0.0.0"),
    port=int(os.getenv("PORT", "8000")),
    debug=os.getenv("DEBUG", "True").lower() == "true",
    default_repo_owner=os.getenv("DEFAULT_REPO_OWNER"),
    default_repo_name=os.getenv("DEFAULT_REPO_NAME")
)

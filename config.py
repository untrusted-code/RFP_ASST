"""
RFP Assistant - Configuration Module

Manages application settings loaded from environment variables.
Uses Pydantic Settings for validation and type safety.
"""

from pydantic_settings import BaseSettings
from pydantic import Field, ConfigDict
from typing import List
import os


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # ========================================================================
    # PYDANTIC CONFIGURATION
    # ========================================================================
    model_config = ConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"  # Ignore extra fields in .env file
    )
    
    # ========================================================================
    # DATABASE CONFIGURATION
    # ========================================================================
    database_url: str = Field(
        default="postgresql://rfp_user:rfp_password_2024@localhost:5432/rfp_assistant",
        alias="DATABASE_URL"
    )
    
    # ========================================================================
    # LLM API KEYS
    # ========================================================================
    openai_api_key: str = Field(default="", alias="OPENAI_API_KEY")
    anthropic_api_key: str = Field(default="", alias="ANTHROPIC_API_KEY")
    
    # ========================================================================
    # LLM CONFIGURATION
    # ========================================================================
    default_llm_provider: str = Field(default="openai", alias="DEFAULT_LLM_PROVIDER")
    openai_model: str = Field(default="gpt-3.5-turbo", alias="OPENAI_MODEL")
    anthropic_model: str = Field(
        default="claude-haiku-3-5-20241022", 
        alias="ANTHROPIC_MODEL"
    )
    
    # ========================================================================
    # DOCUMENT PROCESSING CONFIGURATION
    # ========================================================================
    chunk_size: int = Field(default=15000, alias="CHUNK_SIZE")
    chunk_overlap: int = Field(default=500, alias="CHUNK_OVERLAP")
    question_batch_size: int = Field(default=3, alias="QUESTION_BATCH_SIZE")
    
    # Confidence thresholds
    high_confidence: int = Field(default=90, alias="HIGH_CONFIDENCE")
    mid_confidence: int = Field(default=70, alias="MID_CONFIDENCE")
    low_confidence: int = Field(default=70, alias="LOW_CONFIDENCE")
    
    # ========================================================================
    # FILE STORAGE CONFIGURATION
    # ========================================================================
    upload_dir: str = Field(default="./uploads", alias="UPLOAD_DIR")
    export_dir: str = Field(default="./exports", alias="EXPORT_DIR")
    max_file_size: int = Field(default=52428800, alias="MAX_FILE_SIZE")  # 50 MB
    allowed_extensions: str = Field(
        default=".docx,.pdf,.xlsx,.txt", 
        alias="ALLOWED_EXTENSIONS"
    )
    
    # ========================================================================
    # SERVER CONFIGURATION
    # ========================================================================
    host: str = Field(default="0.0.0.0", alias="HOST")
    port: int = Field(default=8000, alias="PORT")
    environment: str = Field(default="development", alias="ENVIRONMENT")
    cors_origins: str = Field(
        default="http://localhost:5173,http://localhost:3000",
        alias="CORS_ORIGINS"
    )
    
    # ========================================================================
    # LOGGING CONFIGURATION
    # ========================================================================
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    
    # ========================================================================
    # COMPUTED PROPERTIES
    # ========================================================================
    
    @property
    def allowed_extensions_list(self) -> List[str]:
        """Convert comma-separated extensions to list."""
        return [ext.strip() for ext in self.allowed_extensions.split(",")]
    
    @property
    def cors_origins_list(self) -> List[str]:
        """Convert comma-separated CORS origins to list."""
        return [origin.strip() for origin in self.cors_origins.split(",")]
    
    @property
    def is_development(self) -> bool:
        """Check if running in development mode."""
        return self.environment.lower() == "development"
    
    @property
    def is_production(self) -> bool:
        """Check if running in production mode."""
        return self.environment.lower() == "production"
    
    # ========================================================================
    # VALIDATION
    # ========================================================================
    
    def validate_api_keys(self) -> None:
        """Validate that required API keys are set."""
        missing_keys = []
        
        if not self.openai_api_key or self.openai_api_key == "":
            missing_keys.append("OPENAI_API_KEY")
        
        if not self.anthropic_api_key or self.anthropic_api_key == "":
            missing_keys.append("ANTHROPIC_API_KEY")
        
        if missing_keys:
            print(f"⚠️  Warning: Missing API keys: {', '.join(missing_keys)}")
            print("   Set these in your .env file for full functionality")
    
    def validate_directories(self) -> None:
        """Ensure upload and export directories exist."""
        os.makedirs(self.upload_dir, exist_ok=True)
        os.makedirs(self.export_dir, exist_ok=True)
        print(f"✅ Upload directory: {self.upload_dir}")
        print(f"✅ Export directory: {self.export_dir}")


# ============================================================================
# GLOBAL SETTINGS INSTANCE
# ============================================================================

# Create global settings instance
settings = Settings()

# Validate on startup
settings.validate_api_keys()
settings.validate_directories()


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def get_settings() -> Settings:
    """
    Get the global settings instance.
    Useful for dependency injection in FastAPI.
    """
    return settings


def print_settings() -> None:
    """Print current settings (for debugging)."""
    print("\n" + "="*80)
    print("RFP ASSISTANT - CONFIGURATION")
    print("="*80)
    print(f"\n🗄️  Database:")
    print(f"   URL: {settings.database_url}")
    
    print(f"\n🤖 LLM Configuration:")
    print(f"   Default Provider: {settings.default_llm_provider}")
    print(f"   OpenAI Model: {settings.openai_model}")
    print(f"   Anthropic Model: {settings.anthropic_model}")
    print(f"   OpenAI API Key: {'✅ Set' if settings.openai_api_key else '❌ Missing'}")
    print(f"   Anthropic API Key: {'✅ Set' if settings.anthropic_api_key else '❌ Missing'}")
    
    print(f"\n📄 Document Processing:")
    print(f"   Chunk Size: {settings.chunk_size:,} characters")
    print(f"   Chunk Overlap: {settings.chunk_overlap:,} characters")
    print(f"   Question Batch Size: {settings.question_batch_size}")
    print(f"   Confidence Thresholds: {settings.high_confidence}% / {settings.mid_confidence}% / {settings.low_confidence}%")
    
    print(f"\n💾 File Storage:")
    print(f"   Upload Directory: {settings.upload_dir}")
    print(f"   Export Directory: {settings.export_dir}")
    print(f"   Max File Size: {settings.max_file_size / 1024 / 1024:.0f} MB")
    print(f"   Allowed Extensions: {settings.allowed_extensions}")
    
    print(f"\n🌐 Server:")
    print(f"   Host: {settings.host}")
    print(f"   Port: {settings.port}")
    print(f"   Environment: {settings.environment}")
    print(f"   CORS Origins: {settings.cors_origins}")
    
    print(f"\n📊 Logging:")
    print(f"   Log Level: {settings.log_level}")
    
    print("\n" + "="*80 + "\n")


# ============================================================================
# MAIN (for testing)
# ============================================================================

if __name__ == "__main__":
    print_settings()

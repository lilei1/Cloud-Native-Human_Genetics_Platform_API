"""
Configuration settings for the Cloud-Native Human Genetics Platform API.
"""

from pydantic_settings import BaseSettings
from typing import List, Optional
import os

class Settings(BaseSettings):
    """Application settings."""
    
    # Application
    APP_NAME: str = "Cloud-Native Human Genetics Platform API"
    VERSION: str = "0.1.0"
    DEBUG: bool = False
    ENVIRONMENT: str = "development"  # Added missing field
    
    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    # CORS
    ALLOWED_HOSTS: str = "*"  # Changed from List[str] to str
    
    # Security
    SECRET_KEY: str = "your-secret-key-here"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Database
    DATABASE_URL: str = "postgresql://user:password@localhost/genetics_platform"
    DATABASE_POOL_SIZE: int = 10
    DATABASE_MAX_OVERFLOW: int = 20
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379"
    
    # AWS Configuration
    AWS_ACCESS_KEY_ID: Optional[str] = None
    AWS_SECRET_ACCESS_KEY: Optional[str] = None
    AWS_REGION: str = "us-east-1"
    AWS_S3_BUCKET: str = "genetics-platform-data"
    AWS_BATCH_JOB_QUEUE: str = "genetics-pipeline-queue"
    AWS_STEP_FUNCTIONS_ARN: Optional[str] = None
    
    # Pipeline Configuration
    PIPELINE_TIMEOUT_HOURS: int = 72
    MAX_CONCURRENT_JOBS: int = 10
    
    # Quality Control Thresholds
    QC_CALL_RATE_THRESHOLD: float = 0.98
    QC_MAF_THRESHOLD: float = 0.01
    QC_HWE_THRESHOLD: float = 1e-6
    QC_MISSINGNESS_THRESHOLD: float = 0.02
    
    # GWAS Configuration
    GWAS_MIN_SAMPLE_SIZE: int = 100
    GWAS_MAX_PCS: int = 20
    
    # PRS Configuration
    PRS_CLUMPING_R2: float = 0.1
    PRS_CLUMPING_KB: int = 250
    PRS_P_THRESHOLD: float = 5e-8
    
    # File Storage
    MAX_FILE_SIZE_MB: int = 1024  # 1GB
    SUPPORTED_FORMATS: str = ".vcf,.vcf.gz,.bgen,.bed,.bim,.fam"  # Changed from List[str] to str
    
    # Monitoring
    ENABLE_METRICS: bool = True
    METRICS_PORT: int = 9090
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"
    
    class Config:
        env_file = ".env"
        case_sensitive = True
    
    @property
    def allowed_hosts_list(self) -> List[str]:
        """Convert ALLOWED_HOSTS string to list."""
        if self.ALLOWED_HOSTS == "*":
            return ["*"]
        return [host.strip() for host in self.ALLOWED_HOSTS.split(",")]
    
    @property
    def supported_formats_list(self) -> List[str]:
        """Convert SUPPORTED_FORMATS string to list."""
        return [fmt.strip() for fmt in self.SUPPORTED_FORMATS.split(",")]

# Create settings instance
settings = Settings()

# Environment-specific overrides
if os.getenv("ENVIRONMENT") == "production":
    settings.DEBUG = False
    settings.LOG_LEVEL = "WARNING"
elif os.getenv("ENVIRONMENT") == "development":
    settings.DEBUG = True
    settings.LOG_LEVEL = "DEBUG"


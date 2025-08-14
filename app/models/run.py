"""
Run model for tracking genomic analysis jobs.
"""

from sqlalchemy import Column, Integer, String, DateTime, Text, JSON, Enum, ForeignKey, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from datetime import datetime

from app.core.database import Base

class RunStatus(str, enum.Enum):
    """Status of a genomic analysis run."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class PipelineType(str, enum.Enum):
    """Type of genomic analysis pipeline."""
    QC = "qc"
    GWAS = "gwas"
    FINE_MAPPING = "fine_mapping"
    COLOCALIZATION = "colocalization"
    PRS = "prs"
    FULL_PIPELINE = "full_pipeline"

class Run(Base):
    """Model for genomic analysis runs."""
    
    __tablename__ = "runs"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True)
    
    # Run identification
    run_id = Column(String(255), unique=True, index=True, nullable=False)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    
    # Pipeline configuration
    pipeline_type = Column(Enum(PipelineType), nullable=False)
    pipeline_version = Column(String(100), nullable=False)
    parameters = Column(JSON, nullable=False)
    
    # Status and progress
    status = Column(Enum(RunStatus), default=RunStatus.PENDING, nullable=False)
    progress = Column(Float, default=0.0)  # 0.0 to 1.0
    current_step = Column(String(255))
    
    # Input data
    input_files = Column(JSON, nullable=False)  # S3 paths and metadata
    input_metadata = Column(JSON)  # Sample counts, variant counts, etc.
    
    # Output data
    output_files = Column(JSON)  # S3 paths to results
    output_metadata = Column(JSON)  # Summary statistics, QC metrics
    
    # Execution details
    aws_batch_job_id = Column(String(255))
    aws_step_function_execution_arn = Column(String(255))
    started_at = Column(DateTime(timezone=True))
    completed_at = Column(DateTime(timezone=True))
    
    # Error handling
    error_message = Column(Text)
    error_details = Column(JSON)
    
    # Resource usage
    cpu_seconds = Column(Integer)
    memory_mb = Column(Integer)
    cost_usd = Column(Float)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user_id = Column(Integer, ForeignKey("users.id"))
    user = relationship("User", back_populates="runs")
    
    analyses = relationship("Analysis", back_populates="run")
    
    def __repr__(self):
        return f"<Run(id={self.id}, run_id='{self.run_id}', status='{self.status}')>"
    
    @property
    def duration(self) -> float:
        """Calculate run duration in seconds."""
        if self.started_at and self.completed_at:
            return (self.completed_at - self.started_at).total_seconds()
        elif self.started_at:
            return (datetime.utcnow() - self.started_at).total_seconds()
        return 0.0
    
    @property
    def is_active(self) -> bool:
        """Check if run is currently active."""
        return self.status in [RunStatus.PENDING, RunStatus.RUNNING]
    
    def update_progress(self, progress: float, step: str = None):
        """Update run progress and current step."""
        self.progress = max(0.0, min(1.0, progress))
        if step:
            self.current_step = step
        self.updated_at = datetime.utcnow()
    
    def mark_started(self):
        """Mark run as started."""
        self.status = RunStatus.RUNNING
        self.started_at = datetime.utcnow()
        self.progress = 0.0
    
    def mark_completed(self, output_files: dict, output_metadata: dict):
        """Mark run as completed."""
        self.status = RunStatus.COMPLETED
        self.completed_at = datetime.utcnow()
        self.progress = 1.0
        self.output_files = output_files
        self.output_metadata = output_metadata
    
    def mark_failed(self, error_message: str, error_details: dict = None):
        """Mark run as failed."""
        self.status = RunStatus.FAILED
        self.completed_at = datetime.utcnow()
        self.error_message = error_message
        self.error_details = error_details


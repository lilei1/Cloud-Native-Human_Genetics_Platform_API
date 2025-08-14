"""
Pydantic schemas for status and progress tracking.
"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime

from app.models.run import RunStatus

class StatusResponse(BaseModel):
    """Schema for run status response."""
    run_id: str
    status: RunStatus
    progress: float
    current_step: Optional[str]
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    error_message: Optional[str]
    
    class Config:
        from_attributes = True

class ProgressUpdate(BaseModel):
    """Schema for detailed progress information."""
    run_id: str
    status: RunStatus
    progress: float
    current_step: Optional[str]
    estimated_completion: Optional[datetime]
    steps_completed: Optional[int]
    total_steps: Optional[int]
    current_step_progress: Optional[float]

class StepProgress(BaseModel):
    """Schema for individual step progress."""
    step_name: str
    step_number: int
    total_steps: int
    progress: float
    status: str
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    error_message: Optional[str]

class PipelineStatus(BaseModel):
    """Schema for pipeline execution status."""
    run_id: str
    pipeline_type: str
    pipeline_version: str
    overall_status: RunStatus
    overall_progress: float
    current_step: Optional[str]
    steps: list[StepProgress]
    resource_usage: Optional[Dict[str, Any]]
    estimated_completion: Optional[datetime]

class BatchStatus(BaseModel):
    """Schema for batch job status."""
    batch_id: str
    total_jobs: int
    completed_jobs: int
    failed_jobs: int
    running_jobs: int
    pending_jobs: int
    overall_progress: float
    started_at: datetime
    estimated_completion: Optional[datetime]

class JobMetrics(BaseModel):
    """Schema for job execution metrics."""
    run_id: str
    cpu_seconds: Optional[int]
    memory_mb: Optional[int]
    cost_usd: Optional[float]
    input_data_size_gb: Optional[float]
    output_data_size_gb: Optional[float]
    execution_time_seconds: Optional[float]


"""
Pydantic schemas for run-related data models.
"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime
from enum import Enum

from app.models.run import RunStatus, PipelineType

class RunCreate(BaseModel):
    """Schema for creating a new run."""
    name: str = Field(..., description="Name of the run")
    description: Optional[str] = Field(None, description="Description of the run")
    pipeline_type: PipelineType = Field(..., description="Type of pipeline to run")
    pipeline_version: str = Field(..., description="Version of the pipeline")
    parameters: Dict[str, Any] = Field(..., description="Pipeline parameters")
    input_files: List[Dict[str, Any]] = Field(..., description="Input file information")
    input_metadata: Optional[Dict[str, Any]] = Field(None, description="Input metadata")

class RunResponse(BaseModel):
    """Schema for run response."""
    id: int
    run_id: str
    name: str
    description: Optional[str]
    pipeline_type: PipelineType
    pipeline_version: str
    parameters: Dict[str, Any]
    status: RunStatus
    progress: float
    current_step: Optional[str]
    input_files: List[Dict[str, Any]]
    input_metadata: Optional[Dict[str, Any]]
    output_files: Optional[Dict[str, Any]]
    output_metadata: Optional[Dict[str, Any]]
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class RunList(BaseModel):
    """Schema for run list items."""
    id: int
    run_id: str
    name: str
    pipeline_type: PipelineType
    status: RunStatus
    progress: float
    current_step: Optional[str]
    created_at: datetime
    started_at: Optional[datetime]
    
    class Config:
        from_attributes = True

class RunUpdate(BaseModel):
    """Schema for updating a run."""
    name: Optional[str] = None
    description: Optional[str] = None
    parameters: Optional[Dict[str, Any]] = None

class RunStatusUpdate(BaseModel):
    """Schema for updating run status."""
    status: RunStatus
    progress: Optional[float] = None
    current_step: Optional[str] = None
    error_message: Optional[str] = None
    error_details: Optional[Dict[str, Any]] = None

class PipelineConfig(BaseModel):
    """Schema for pipeline configuration."""
    pipeline_type: PipelineType
    version: str
    parameters: Dict[str, Any]
    resource_requirements: Optional[Dict[str, Any]] = None
    timeout_hours: Optional[int] = None

class InputFileInfo(BaseModel):
    """Schema for input file information."""
    filename: str
    file_type: str
    size_bytes: int
    checksum: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None

class OutputFileInfo(BaseModel):
    """Schema for output file information."""
    filename: str
    file_type: str
    size_bytes: int
    s3_path: str
    checksum: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


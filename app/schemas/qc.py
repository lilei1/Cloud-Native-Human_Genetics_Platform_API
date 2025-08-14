"""
Pydantic schemas for quality control data models.
"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime

class QCResponse(BaseModel):
    """Schema for QC response."""
    analysis_id: str
    run_id: str
    analysis_type: str
    status: str
    results: Optional[Dict[str, Any]]
    quality_metrics: Optional[Dict[str, Any]]
    created_at: datetime
    
    class Config:
        from_attributes = True

class QCMetrics(BaseModel):
    """Schema for QC metrics."""
    sample_count: int
    variant_count: int
    call_rate: float
    maf_distribution: Dict[str, float]
    hwe_p_values: Dict[str, float]
    missingness: Dict[str, float]

class QCPlotData(BaseModel):
    """Schema for QC plot data."""
    plot_type: str
    data: Dict[str, Any]

class QCSummary(BaseModel):
    """Schema for QC summary."""
    overall_status: str
    sample_qc: Dict[str, Any]
    variant_qc: Dict[str, Any]
    recommendations: List[str]


"""
Pydantic schemas for report-related data models.
"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime

class ReportResponse(BaseModel):
    """Schema for report response."""
    report_id: str
    run_id: str
    report_type: str
    format: str
    generated_at: str
    content: Dict[str, Any]

class ReportSummary(BaseModel):
    """Schema for report summary."""
    run_id: str
    available_reports: List[Dict[str, Any]]
    total_reports: int


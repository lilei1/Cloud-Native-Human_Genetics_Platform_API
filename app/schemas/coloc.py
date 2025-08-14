"""
Pydantic schemas for colocalization data models.
"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime

class ColocResponse(BaseModel):
    """Schema for colocalization response."""
    analysis_id: str
    run_id: str
    analysis_type: str
    status: str
    results: Optional[Dict[str, Any]]
    created_at: datetime
    
    class Config:
        from_attributes = True

class ColocResult(BaseModel):
    """Schema for colocalization result."""
    locus_id: str
    chromosome: str
    position: int
    trait: str
    tissue: str
    pp4: float
    pp3: float
    pp2: float
    pp1: float
    gene: Optional[str]

class ColocSummary(BaseModel):
    """Schema for colocalization summary."""
    total_loci: int
    colocalized_loci: int
    strong_colocalization: int
    moderate_colocalization: int
    tissue_distribution: Dict[str, int]
    trait_distribution: Dict[str, int]


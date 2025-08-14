"""
Pydantic schemas for locus-related data models.
"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime

class LocusResponse(BaseModel):
    """Schema for locus response."""
    locus_id: str
    chromosome: str
    start_position: int
    end_position: int
    top_p_value: float
    gene_count: int

class LocusDetail(BaseModel):
    """Schema for detailed locus information."""
    locus_id: str
    chromosome: str
    start_position: int
    end_position: int
    genes: List[str]
    top_variants: List[Dict[str, Any]]
    gwas_signals: List[Dict[str, Any]]

class FineMappingResult(BaseModel):
    """Schema for fine-mapping results."""
    locus_id: str
    method: str
    credible_sets: List[Dict[str, Any]]
    convergence: str
    model_comparison: Dict[str, Any]


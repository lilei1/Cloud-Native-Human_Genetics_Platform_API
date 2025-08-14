"""
Locus endpoint for exploring genetic loci and fine-mapping results.
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
import structlog

from app.core.database import get_db
from app.models.run import Run
from app.models.analysis import Analysis, AnalysisType
from app.schemas.locus import LocusResponse, LocusDetail, FineMappingResult
from app.services.locus_service import LocusService

logger = structlog.get_logger()
router = APIRouter()

@router.get("/{locus_id}", response_model=LocusDetail)
async def get_locus(
    locus_id: str,
    run_id: Optional[str] = Query(None, description="Filter by specific run"),
    db: Session = Depends(get_db)
):
    """Get detailed information about a specific genetic locus."""
    try:
        locus_service = LocusService()
        locus = await locus_service.get_locus(locus_id, run_id)
        
        if not locus:
            raise HTTPException(status_code=404, detail="Locus not found")
        
        return locus
    except Exception as e:
        logger.error("Failed to get locus", locus_id=locus_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to retrieve locus information")

@router.get("/search", response_model=List[LocusResponse])
async def search_loci(
    chromosome: Optional[str] = Query(None, description="Chromosome number"),
    start_position: Optional[int] = Query(None, description="Start position (bp)"),
    end_position: Optional[int] = Query(None, description="End position (bp)"),
    gene_name: Optional[str] = Query(None, description="Gene name or symbol"),
    p_value_threshold: Optional[float] = Query(5e-8, description="P-value threshold"),
    run_id: Optional[str] = Query(None, description="Filter by specific run"),
    db: Session = Depends(get_db)
):
    """Search for loci based on various criteria."""
    try:
        locus_service = LocusService()
        loci = await locus_service.search_loci(
            chromosome=chromosome,
            start_position=start_position,
            end_position=end_position,
            gene_name=gene_name,
            p_value_threshold=p_value_threshold,
            run_id=run_id
        )
        
        return loci
    except Exception as e:
        logger.error("Failed to search loci", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to search loci")

@router.get("/{locus_id}/fine-mapping", response_model=FineMappingResult)
async def get_fine_mapping(
    locus_id: str,
    run_id: Optional[str] = Query(None, description="Filter by specific run"),
    db: Session = Depends(get_db)
):
    """Get fine-mapping results for a specific locus."""
    try:
        locus_service = LocusService()
        fine_mapping = await locus_service.get_fine_mapping(locus_id, run_id)
        
        if not fine_mapping:
            raise HTTPException(status_code=404, detail="Fine-mapping results not found")
        
        return fine_mapping
    except Exception as e:
        logger.error("Failed to get fine-mapping results", locus_id=locus_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to retrieve fine-mapping results")

@router.get("/{locus_id}/variants")
async def get_locus_variants(
    locus_id: str,
    run_id: Optional[str] = Query(None, description="Filter by specific run"),
    include_ld: bool = Query(True, description="Include linkage disequilibrium information"),
    db: Session = Depends(get_db)
):
    """Get variants within a locus."""
    try:
        locus_service = LocusService()
        variants = await locus_service.get_locus_variants(locus_id, run_id, include_ld)
        
        return {
            "locus_id": locus_id,
            "variants": variants,
            "total_count": len(variants)
        }
    except Exception as e:
        logger.error("Failed to get locus variants", locus_id=locus_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to retrieve locus variants")

@router.get("/{locus_id}/genes")
async def get_locus_genes(
    locus_id: str,
    run_id: Optional[str] = Query(None, description="Filter by specific run"),
    db: Session = Depends(get_db)
):
    """Get genes within a locus."""
    try:
        locus_service = LocusService()
        genes = await locus_service.get_locus_genes(locus_id, run_id)
        
        return {
            "locus_id": locus_id,
            "genes": genes,
            "total_count": len(genes)
        }
    except Exception as e:
        logger.error("Failed to get locus genes", locus_id=locus_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to retrieve locus genes")

@router.get("/{locus_id}/plots")
async def get_locus_plots(
    locus_id: str,
    plot_type: str = Query("manhattan", description="Type of plot: manhattan, regional, gene_track"),
    run_id: Optional[str] = Query(None, description="Filter by specific run"),
    db: Session = Depends(get_db)
):
    """Get plot data for a locus."""
    try:
        locus_service = LocusService()
        plot_data = await locus_service.get_locus_plots(locus_id, plot_type, run_id)
        
        return {
            "locus_id": locus_id,
            "plot_type": plot_type,
            "plot_data": plot_data
        }
    except Exception as e:
        logger.error("Failed to get locus plots", locus_id=locus_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to retrieve locus plots")

@router.get("/{locus_id}/colocalization")
async def get_locus_colocalization(
    locus_id: str,
    run_id: Optional[str] = Query(None, description="Filter by specific run"),
    db: Session = Depends(get_db)
):
    """Get colocalization results for a locus."""
    try:
        locus_service = LocusService()
        colocalization = await locus_service.get_locus_colocalization(locus_id, run_id)
        
        return {
            "locus_id": locus_id,
            "colocalization_results": colocalization
        }
    except Exception as e:
        logger.error("Failed to get locus colocalization", locus_id=locus_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to retrieve colocalization results")


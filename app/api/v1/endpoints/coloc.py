"""
Colocalization endpoint for analyzing genetic signal overlap.
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
import structlog

from app.core.database import get_db
from app.models.run import Run
from app.models.analysis import Analysis, AnalysisType
from app.schemas.coloc import ColocResponse, ColocResult, ColocSummary
from app.services.coloc_service import ColocService

logger = structlog.get_logger()
router = APIRouter()

@router.get("/{run_id}", response_model=ColocResponse)
async def get_colocalization_results(
    run_id: str,
    db: Session = Depends(get_db)
):
    """Get colocalization results for a specific run."""
    run = db.query(Run).filter(Run.run_id == run_id).first()
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    
    # Get colocalization analysis
    coloc_analysis = db.query(Analysis).filter(
        Analysis.run_id == run.id,
        Analysis.analysis_type == AnalysisType.COLOCALIZATION
    ).first()
    
    if not coloc_analysis:
        raise HTTPException(status_code=404, detail="Colocalization analysis not found for this run")
    
    return ColocResponse.from_orm(coloc_analysis)

@router.get("/{run_id}/summary", response_model=ColocSummary)
async def get_colocalization_summary(
    run_id: str,
    db: Session = Depends(get_db)
):
    """Get a summary of colocalization results."""
    run = db.query(Run).filter(Run.run_id == run_id).first()
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    
    try:
        coloc_service = ColocService()
        summary = await coloc_service.get_colocalization_summary(run)
        return summary
    except Exception as e:
        logger.error("Failed to get colocalization summary", run_id=run_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to retrieve colocalization summary")

@router.get("/{run_id}/loci", response_model=List[ColocResult])
async def get_colocalized_loci(
    run_id: str,
    pp4_threshold: float = Query(0.75, description="PP4 threshold for colocalization"),
    tissue: Optional[str] = Query(None, description="Filter by tissue type"),
    db: Session = Depends(get_db)
):
    """Get loci with significant colocalization evidence."""
    run = db.query(Run).filter(Run.run_id == run_id).first()
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    
    try:
        coloc_service = ColocService()
        loci = await coloc_service.get_colocalized_loci(
            run, 
            pp4_threshold=pp4_threshold,
            tissue=tissue
        )
        return loci
    except Exception as e:
        logger.error("Failed to get colocalized loci", run_id=run_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to retrieve colocalized loci")

@router.get("/{run_id}/tissues")
async def get_available_tissues(
    run_id: str,
    db: Session = Depends(get_db)
):
    """Get list of available tissues for colocalization analysis."""
    run = db.query(Run).filter(Run.run_id == run_id).first()
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    
    try:
        coloc_service = ColocService()
        tissues = await coloc_service.get_available_tissues(run)
        return {"tissues": tissues}
    except Exception as e:
        logger.error("Failed to get available tissues", run_id=run_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to retrieve available tissues")

@router.get("/{run_id}/comparison")
async def compare_colocalization_methods(
    run_id: str,
    db: Session = Depends(get_db)
):
    """Compare results from different colocalization methods."""
    run = db.query(Run).filter(Run.run_id == run_id).first()
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    
    try:
        coloc_service = ColocService()
        comparison = await coloc_service.compare_methods(run)
        return comparison
    except Exception as e:
        logger.error("Failed to compare colocalization methods", run_id=run_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to compare colocalization methods")

@router.post("/{run_id}/reprocess")
async def reprocess_colocalization(
    run_id: str,
    method: Optional[str] = Query(None, description="Specific method to reprocess"),
    db: Session = Depends(get_db)
):
    """Reprocess colocalization analysis for a run."""
    run = db.query(Run).filter(Run.run_id == run_id).first()
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    
    if run.status not in ["completed", "failed"]:
        raise HTTPException(status_code=400, detail="Can only reprocess completed or failed runs")
    
    try:
        coloc_service = ColocService()
        await coloc_service.reprocess_colocalization(run, method)
        
        logger.info("Colocalization reprocessing initiated", run_id=run_id, method=method)
        return {"message": "Colocalization reprocessing initiated successfully"}
        
    except Exception as e:
        logger.error("Failed to initiate colocalization reprocessing", run_id=run_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to initiate colocalization reprocessing")

@router.get("/{run_id}/plots")
async def get_colocalization_plots(
    run_id: str,
    plot_type: str = Query("pp_plot", description="Type of plot: pp_plot, tissue_heatmap, locus_plot"),
    locus_id: Optional[str] = Query(None, description="Specific locus for locus plots"),
    db: Session = Depends(get_db)
):
    """Get plot data for colocalization results."""
    run = db.query(Run).filter(Run.run_id == run_id).first()
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    
    try:
        coloc_service = ColocService()
        plot_data = await coloc_service.get_plots(run, plot_type, locus_id)
        
        return {
            "run_id": run_id,
            "plot_type": plot_type,
            "plot_data": plot_data
        }
    except Exception as e:
        logger.error("Failed to get colocalization plots", run_id=run_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to retrieve colocalization plots")


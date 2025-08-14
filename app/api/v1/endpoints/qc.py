"""
Quality Control endpoint for monitoring and retrieving QC results.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
import structlog

from app.core.database import get_db
from app.models.run import Run
from app.models.analysis import Analysis, AnalysisType
from app.schemas.qc import QCResponse, QCMetrics, QCPlotData
from app.services.qc_service import QCService

logger = structlog.get_logger()
router = APIRouter()

@router.get("/{run_id}", response_model=QCResponse)
async def get_run_qc(
    run_id: str,
    db: Session = Depends(get_db)
):
    """Get quality control results for a specific run."""
    run = db.query(Run).filter(Run.run_id == run_id).first()
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    
    # Get QC analysis
    qc_analysis = db.query(Analysis).filter(
        Analysis.run_id == run.id,
        Analysis.analysis_type.in_([AnalysisType.SAMPLE_QC, AnalysisType.VARIANT_QC])
    ).first()
    
    if not qc_analysis:
        raise HTTPException(status_code=404, detail="QC analysis not found for this run")
    
    return QCResponse.from_orm(qc_analysis)

@router.get("/{run_id}/metrics", response_model=QCMetrics)
async def get_qc_metrics(
    run_id: str,
    db: Session = Depends(get_db)
):
    """Get detailed QC metrics for a run."""
    run = db.query(Run).filter(Run.run_id == run_id).first()
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    
    try:
        qc_service = QCService()
        metrics = await qc_service.get_qc_metrics(run)
        return metrics
    except Exception as e:
        logger.error("Failed to get QC metrics", run_id=run_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to retrieve QC metrics")

@router.get("/{run_id}/plots", response_model=QCPlotData)
async def get_qc_plots(
    run_id: str,
    plot_type: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get QC plot data for visualization."""
    run = db.query(Run).filter(Run.run_id == run_id).first()
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    
    try:
        qc_service = QCService()
        plot_data = await qc_service.get_qc_plots(run, plot_type)
        return plot_data
    except Exception as e:
        logger.error("Failed to get QC plots", run_id=run_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to retrieve QC plots")

@router.get("/{run_id}/summary")
async def get_qc_summary(
    run_id: str,
    db: Session = Depends(get_db)
):
    """Get a summary of QC results with pass/fail status."""
    run = db.query(Run).filter(Run.run_id == run_id).first()
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    
    try:
        qc_service = QCService()
        summary = await qc_service.get_qc_summary(run)
        return summary
    except Exception as e:
        logger.error("Failed to get QC summary", run_id=run_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to retrieve QC summary")

@router.post("/{run_id}/reprocess")
async def reprocess_qc(
    run_id: str,
    db: Session = Depends(get_db)
):
    """Reprocess QC analysis for a run."""
    run = db.query(Run).filter(Run.run_id == run_id).first()
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    
    if run.status not in ["completed", "failed"]:
        raise HTTPException(status_code=400, detail="Can only reprocess completed or failed runs")
    
    try:
        qc_service = QCService()
        await qc_service.reprocess_qc(run)
        
        logger.info("QC reprocessing initiated", run_id=run_id)
        return {"message": "QC reprocessing initiated successfully"}
        
    except Exception as e:
        logger.error("Failed to initiate QC reprocessing", run_id=run_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to initiate QC reprocessing")

@router.get("/batch/{batch_id}")
async def get_batch_qc(
    batch_id: str,
    db: Session = Depends(get_db)
):
    """Get QC results for all runs in a batch."""
    # This would be implemented based on your batch tracking system
    # For now, returning a placeholder
    return {"message": "Batch QC endpoint - to be implemented", "batch_id": batch_id}


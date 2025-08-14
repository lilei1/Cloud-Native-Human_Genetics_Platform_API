"""
Status endpoint for monitoring job progress and status.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
import structlog

from app.core.database import get_db
from app.models.run import Run, RunStatus
from app.schemas.status import StatusResponse, ProgressUpdate
from app.services.pipeline_service import PipelineService

logger = structlog.get_logger()
router = APIRouter()

@router.get("/{run_id}", response_model=StatusResponse)
async def get_run_status(
    run_id: str,
    db: Session = Depends(get_db)
):
    """Get the current status and progress of a run."""
    run = db.query(Run).filter(Run.run_id == run_id).first()
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    
    # Get real-time status from pipeline service if running
    if run.status in [RunStatus.RUNNING, RunStatus.PENDING]:
        try:
            pipeline_service = PipelineService()
            live_status = await pipeline_service.get_job_status(run)
            
            # Update local status if different
            if live_status.status != run.status or live_status.progress != run.progress:
                run.status = live_status.status
                run.progress = live_status.progress
                run.current_step = live_status.current_step
                db.commit()
        except Exception as e:
            logger.warning("Failed to get live status", run_id=run_id, error=str(e))
    
    return StatusResponse.from_orm(run)

@router.get("/{run_id}/progress", response_model=ProgressUpdate)
async def get_run_progress(
    run_id: str,
    db: Session = Depends(get_db)
):
    """Get detailed progress information for a run."""
    run = db.query(Run).filter(Run.run_id == run_id).first()
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    
    # Get detailed progress from pipeline service
    try:
        pipeline_service = PipelineService()
        progress_details = await pipeline_service.get_job_progress(run)
        
        return ProgressUpdate(
            run_id=run_id,
            status=run.status,
            progress=run.progress,
            current_step=run.current_step,
            estimated_completion=progress_details.estimated_completion,
            steps_completed=progress_details.steps_completed,
            total_steps=progress_details.total_steps,
            current_step_progress=progress_details.current_step_progress
        )
    except Exception as e:
        logger.warning("Failed to get progress details", run_id=run_id, error=str(e))
        
        # Fallback to basic progress
        return ProgressUpdate(
            run_id=run_id,
            status=run.status,
            progress=run.progress,
            current_step=run.current_step
        )

@router.get("/active/count")
async def get_active_runs_count(db: Session = Depends(get_db)):
    """Get count of currently active runs."""
    active_count = db.query(Run).filter(
        Run.status.in_([RunStatus.PENDING, RunStatus.RUNNING])
    ).count()
    
    return {"active_runs": active_count}

@router.get("/active/list")
async def get_active_runs(db: Session = Depends(get_db)):
    """Get list of currently active runs with basic status."""
    active_runs = db.query(Run).filter(
        Run.status.in_([RunStatus.PENDING, RunStatus.RUNNING])
    ).all()
    
    return [{
        "run_id": run.run_id,
        "name": run.name,
        "pipeline_type": run.pipeline_type,
        "status": run.status,
        "progress": run.progress,
        "current_step": run.current_step,
        "started_at": run.started_at
    } for run in active_runs]

@router.post("/{run_id}/refresh")
async def refresh_run_status(
    run_id: str,
    db: Session = Depends(get_db)
):
    """Manually refresh the status of a run from the pipeline service."""
    run = db.query(Run).filter(Run.run_id == run_id).first()
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    
    try:
        pipeline_service = PipelineService()
        live_status = await pipeline_service.get_job_status(run)
        
        # Update local status
        run.status = live_status.status
        run.progress = live_status.progress
        run.current_step = live_status.current_step
        
        if live_status.status == RunStatus.COMPLETED:
            run.completed_at = live_status.completed_at
            run.output_files = live_status.output_files
            run.output_metadata = live_status.output_metadata
        elif live_status.status == RunStatus.FAILED:
            run.completed_at = live_status.completed_at
            run.error_message = live_status.error_message
            run.error_details = live_status.error_details
        
        db.commit()
        
        logger.info("Run status refreshed", run_id=run_id, new_status=live_status.status)
        return {"message": "Status refreshed successfully", "new_status": live_status.status}
        
    except Exception as e:
        logger.error("Failed to refresh run status", run_id=run_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to refresh status")


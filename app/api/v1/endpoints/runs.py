"""
Runs endpoint for job submission and management.
"""

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import List, Optional
import uuid
import structlog

from app.core.database import get_db
from app.models.run import Run, RunStatus, PipelineType
from app.schemas.run import RunCreate, RunResponse, RunList
from app.services.pipeline_service import PipelineService
from app.services.storage_service import StorageService

logger = structlog.get_logger()
router = APIRouter()

@router.post("/", response_model=RunResponse)
async def create_run(
    run_data: RunCreate,
    db: Session = Depends(get_db)
):
    """Submit a new genomic analysis job."""
    try:
        # Generate unique run ID
        run_id = f"run_{uuid.uuid4().hex[:8]}"
        
        # Create run record
        run = Run(
            run_id=run_id,
            name=run_data.name,
            description=run_data.description,
            pipeline_type=run_data.pipeline_type,
            pipeline_version=run_data.pipeline_version,
            parameters=run_data.parameters,
            input_files=run_data.input_files,
            input_metadata=run_data.input_metadata
        )
        
        db.add(run)
        db.commit()
        db.refresh(run)
        
        logger.info("Run created successfully", run_id=run_id, pipeline_type=run_data.pipeline_type)
        
        # Submit to pipeline service
        pipeline_service = PipelineService()
        await pipeline_service.submit_job(run)
        
        return RunResponse.from_orm(run)
        
    except Exception as e:
        logger.error("Failed to create run", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to create run")

@router.get("/", response_model=List[RunList])
async def list_runs(
    skip: int = 0,
    limit: int = 100,
    status: Optional[RunStatus] = None,
    pipeline_type: Optional[PipelineType] = None,
    db: Session = Depends(get_db)
):
    """List all runs with optional filtering."""
    query = db.query(Run)
    
    if status:
        query = query.filter(Run.status == status)
    if pipeline_type:
        query = query.filter(Run.pipeline_type == pipeline_type)
    
    runs = query.offset(skip).limit(limit).all()
    return [RunList.from_orm(run) for run in runs]

@router.get("/{run_id}", response_model=RunResponse)
async def get_run(
    run_id: str,
    db: Session = Depends(get_db)
):
    """Get detailed information about a specific run."""
    run = db.query(Run).filter(Run.run_id == run_id).first()
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    
    return RunResponse.from_orm(run)

@router.delete("/{run_id}")
async def cancel_run(
    run_id: str,
    db: Session = Depends(get_db)
):
    """Cancel a running or pending job."""
    run = db.query(Run).filter(Run.run_id == run_id).first()
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    
    if run.status not in [RunStatus.PENDING, RunStatus.RUNNING]:
        raise HTTPException(status_code=400, detail="Cannot cancel completed or failed runs")
    
    # Cancel in pipeline service
    pipeline_service = PipelineService()
    await pipeline_service.cancel_job(run)
    
    # Update status
    run.status = RunStatus.CANCELLED
    db.commit()
    
    logger.info("Run cancelled successfully", run_id=run_id)
    return {"message": "Run cancelled successfully"}

@router.post("/{run_id}/upload")
async def upload_input_files(
    run_id: str,
    files: List[UploadFile] = File(...),
    db: Session = Depends(get_db)
):
    """Upload input files for a run."""
    run = db.query(Run).filter(Run.run_id == run_id).first()
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    
    if run.status != RunStatus.PENDING:
        raise HTTPException(status_code=400, detail="Cannot upload files to non-pending runs")
    
    try:
        storage_service = StorageService()
        uploaded_files = []
        
        for file in files:
            # Validate file format
            if not any(file.filename.endswith(ext) for ext in [".vcf", ".vcf.gz", ".bgen", ".bed", ".bim", ".fam"]):
                raise HTTPException(status_code=400, detail=f"Unsupported file format: {file.filename}")
            
            # Upload to S3
            file_path = await storage_service.upload_file(file, run_id)
            uploaded_files.append({
                "filename": file.filename,
                "s3_path": file_path,
                "size_bytes": file.size
            })
        
        # Update run with uploaded files
        run.input_files = uploaded_files
        db.commit()
        
        logger.info("Files uploaded successfully", run_id=run_id, file_count=len(uploaded_files))
        return {"message": "Files uploaded successfully", "files": uploaded_files}
        
    except Exception as e:
        logger.error("Failed to upload files", run_id=run_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to upload files")


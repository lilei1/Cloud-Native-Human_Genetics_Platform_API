"""
Reports endpoint for generating and downloading analysis reports.
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import FileResponse, StreamingResponse
from sqlalchemy.orm import Session
from typing import List, Optional
import structlog
import io

from app.core.database import get_db
from app.models.run import Run
from app.schemas.report import ReportResponse, ReportSummary
from app.services.report_service import ReportService

logger = structlog.get_logger()
router = APIRouter()

@router.get("/{run_id}", response_model=ReportResponse)
async def get_run_report(
    run_id: str,
    report_type: str = Query("comprehensive", description="Type of report: comprehensive, summary, qc_only"),
    format: str = Query("pdf", description="Report format: pdf, html, json"),
    db: Session = Depends(get_db)
):
    """Get a comprehensive report for a specific run."""
    run = db.query(Run).filter(Run.run_id == run_id).first()
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    
    if run.status != "completed":
        raise HTTPException(status_code=400, detail="Reports can only be generated for completed runs")
    
    try:
        report_service = ReportService()
        report = await report_service.generate_report(run, report_type, format)
        return report
    except Exception as e:
        logger.error("Failed to generate report", run_id=run_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to generate report")

@router.get("/{run_id}/download")
async def download_report(
    run_id: str,
    report_type: str = Query("comprehensive", description="Type of report"),
    format: str = Query("pdf", description="Report format"),
    db: Session = Depends(get_db)
):
    """Download a report file for a specific run."""
    run = db.query(Run).filter(Run.run_id == run_id).first()
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    
    if run.status != "completed":
        raise HTTPException(status_code=400, detail="Reports can only be generated for completed runs")
    
    try:
        report_service = ReportService()
        report_file = await report_service.download_report(run, report_type, format)
        
        # Return file as streaming response
        filename = f"{run_id}_{report_type}_{format}.{format}"
        
        if format == "json":
            return StreamingResponse(
                io.StringIO(report_file),
                media_type="application/json",
                headers={"Content-Disposition": f"attachment; filename={filename}"}
            )
        else:
            return FileResponse(
                report_file,
                filename=filename,
                media_type="application/octet-stream"
            )
            
    except Exception as e:
        logger.error("Failed to download report", run_id=run_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to download report")

@router.get("/{run_id}/summary", response_model=ReportSummary)
async def get_report_summary(
    run_id: str,
    db: Session = Depends(get_db)
):
    """Get a summary of available reports for a run."""
    run = db.query(Run).filter(Run.run_id == run_id).first()
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    
    try:
        report_service = ReportService()
        summary = await report_service.get_report_summary(run)
        return summary
    except Exception as e:
        logger.error("Failed to get report summary", run_id=run_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to retrieve report summary")

@router.post("/{run_id}/generate")
async def generate_custom_report(
    run_id: str,
    report_config: dict,
    db: Session = Depends(get_db)
):
    """Generate a custom report based on specific configuration."""
    run = db.query(Run).filter(Run.run_id == run_id).first()
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    
    if run.status != "completed":
        raise HTTPException(status_code=400, detail="Reports can only be generated for completed runs")
    
    try:
        report_service = ReportService()
        report_id = await report_service.generate_custom_report(run, report_config)
        
        logger.info("Custom report generation initiated", run_id=run_id, report_id=report_id)
        return {"message": "Custom report generation initiated", "report_id": report_id}
        
    except Exception as e:
        logger.error("Failed to initiate custom report generation", run_id=run_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to initiate custom report generation")

@router.get("/{run_id}/templates")
async def get_available_templates(
    run_id: str,
    db: Session = Depends(get_db)
):
    """Get available report templates for a run."""
    run = db.query(Run).filter(Run.run_id == run_id).first()
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    
    try:
        report_service = ReportService()
        templates = await report_service.get_available_templates(run)
        return {"templates": templates}
    except Exception as e:
        logger.error("Failed to get report templates", run_id=run_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to retrieve report templates")

@router.get("/{run_id}/preview")
async def preview_report(
    run_id: str,
    report_type: str = Query("comprehensive", description="Type of report"),
    format: str = Query("html", description="Preview format: html, json"),
    db: Session = Depends(get_db)
):
    """Get a preview of a report without generating the full file."""
    run = db.query(Run).filter(Run.run_id == run_id).first()
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    
    if run.status != "completed":
        raise HTTPException(status_code=400, detail="Reports can only be previewed for completed runs")
    
    try:
        report_service = ReportService()
        preview = await report_service.preview_report(run, report_type, format)
        return preview
    except Exception as e:
        logger.error("Failed to preview report", run_id=run_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to preview report")

@router.delete("/{run_id}/reports/{report_id}")
async def delete_report(
    run_id: str,
    report_id: str,
    db: Session = Depends(get_db)
):
    """Delete a specific report."""
    run = db.query(Run).filter(Run.run_id == run_id).first()
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    
    try:
        report_service = ReportService()
        await report_service.delete_report(run, report_id)
        
        logger.info("Report deleted successfully", run_id=run_id, report_id=report_id)
        return {"message": "Report deleted successfully"}
        
    except Exception as e:
        logger.error("Failed to delete report", run_id=run_id, report_id=report_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to delete report")


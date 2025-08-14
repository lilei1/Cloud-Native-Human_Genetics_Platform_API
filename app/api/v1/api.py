"""
Main API router for v1 endpoints.
"""

from fastapi import APIRouter

from app.api.v1.endpoints import runs, status, qc, locus, coloc, reports, auth

api_router = APIRouter()

# Include all endpoint routers
api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])
api_router.include_router(runs.router, prefix="/runs", tags=["runs"])
api_router.include_router(status.router, prefix="/status", tags=["status"])
api_router.include_router(qc.router, prefix="/qc", tags=["quality-control"])
api_router.include_router(locus.router, prefix="/locus", tags=["locus"])
api_router.include_router(coloc.router, prefix="/coloc", tags=["colocalization"])
api_router.include_router(reports.router, prefix="/reports", tags=["reports"])


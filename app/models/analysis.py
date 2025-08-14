"""
Analysis model for storing detailed genomic analysis results.
"""

from sqlalchemy import Column, Integer, String, DateTime, Text, JSON, Enum, ForeignKey, Float, BigInteger
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from datetime import datetime

from app.core.database import Base

class AnalysisType(str, enum.Enum):
    """Type of genomic analysis."""
    SAMPLE_QC = "sample_qc"
    VARIANT_QC = "variant_qc"
    IMPUTATION = "imputation"
    HARMONIZATION = "harmonization"
    GWAS = "gwas"
    FINE_MAPPING = "fine_mapping"
    COLOCALIZATION = "colocalization"
    PRS = "prs"
    HERITABILITY = "heritability"

class AnalysisStatus(str, enum.Enum):
    """Status of an analysis."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"

class Analysis(Base):
    """Model for genomic analysis results."""
    
    __tablename__ = "analyses"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True)
    
    # Analysis identification
    analysis_id = Column(String(255), unique=True, index=True, nullable=False)
    name = Column(String(255), nullable=False)
    analysis_type = Column(Enum(AnalysisType), nullable=False)
    
    # Run relationship
    run_id = Column(Integer, ForeignKey("runs.id"), nullable=False)
    run = relationship("Run", back_populates="analyses")
    
    # Status and progress
    status = Column(Enum(AnalysisStatus), default=AnalysisStatus.PENDING, nullable=False)
    progress = Column(Float, default=0.0)
    current_step = Column(String(255))
    
    # Input data
    input_data = Column(JSON)  # Input files, parameters, metadata
    
    # Results and outputs
    results = Column(JSON)  # Main analysis results
    summary_stats = Column(JSON)  # Summary statistics
    quality_metrics = Column(JSON)  # Quality control metrics
    
    # File outputs
    output_files = Column(JSON)  # S3 paths to result files
    
    # Execution details
    started_at = Column(DateTime(timezone=True))
    completed_at = Column(DateTime(timezone=True))
    error_message = Column(Text)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    def __repr__(self):
        return f"<Analysis(id={self.id}, analysis_id='{self.analysis_id}', type='{self.analysis_type}')>"
    
    @property
    def duration(self) -> float:
        """Calculate analysis duration in seconds."""
        if self.started_at and self.completed_at:
            return (self.completed_at - self.started_at).total_seconds()
        elif self.started_at:
            return (datetime.utcnow() - self.started_at).total_seconds()
        return 0.0
    
    def mark_started(self):
        """Mark analysis as started."""
        self.status = AnalysisStatus.RUNNING
        self.started_at = datetime.utcnow()
        self.progress = 0.0
    
    def mark_completed(self, results: dict, summary_stats: dict = None, quality_metrics: dict = None):
        """Mark analysis as completed."""
        self.status = AnalysisStatus.COMPLETED
        self.completed_at = datetime.utcnow()
        self.progress = 1.0
        self.results = results
        if summary_stats:
            self.summary_stats = summary_stats
        if quality_metrics:
            self.quality_metrics = quality_metrics
    
    def mark_failed(self, error_message: str):
        """Mark analysis as failed."""
        self.status = AnalysisStatus.FAILED
        self.completed_at = datetime.utcnow()
        self.error_message = error_message
    
    def update_progress(self, progress: float, step: str = None):
        """Update analysis progress."""
        self.progress = max(0.0, min(1.0, progress))
        if step:
            self.current_step = step
        self.updated_at = datetime.utcnow()

# Specialized models for different analysis types
class GWASResult(Base):
    """Model for GWAS-specific results."""
    
    __tablename__ = "gwas_results"
    
    id = Column(Integer, primary_key=True, index=True)
    analysis_id = Column(Integer, ForeignKey("analyses.id"), nullable=False)
    
    # GWAS statistics
    total_variants = Column(BigInteger)
    significant_variants = Column(BigInteger)
    genome_wide_significant = Column(BigInteger)
    
    # Quality metrics
    lambda_gc = Column(Float)
    ldsc_intercept = Column(Float)
    heritability = Column(Float)
    
    # Population structure
    pca_variance_explained = Column(JSON)
    
    # Results summary
    top_hits = Column(JSON)  # Top significant variants
    manhattan_data = Column(JSON)  # Data for Manhattan plots
    qq_data = Column(JSON)  # Data for QQ plots
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class FineMappingResult(Base):
    """Model for fine-mapping results."""
    
    __tablename__ = "fine_mapping_results"
    
    id = Column(Integer, primary_key=True, index=True)
    analysis_id = Column(Integer, ForeignKey("analyses.id"), nullable=False)
    
    # Fine-mapping parameters
    window_size_mb = Column(Float)
    method = Column(String(100))  # SuSIE, FINEMAP, etc.
    
    # Results
    loci_count = Column(Integer)
    credible_sets = Column(JSON)  # Credible sets for each locus
    pip_scores = Column(JSON)  # Posterior inclusion probabilities
    
    # Quality metrics
    convergence_status = Column(JSON)
    model_comparison = Column(JSON)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class PRSResult(Base):
    """Model for PRS results."""
    
    __tablename__ = "prs_results"
    
    id = Column(Integer, primary_key=True, index=True)
    analysis_id = Column(Integer, ForeignKey("analyses.id"), nullable=False)
    
    # PRS parameters
    method = Column(String(100))  # LDpred2, PRS-CS, clumping+thresholding
    p_threshold = Column(Float)
    clumping_r2 = Column(Float)
    clumping_kb = Column(Integer)
    
    # Results
    variant_count = Column(Integer)
    prs_scores = Column(JSON)  # Individual PRS scores
    performance_metrics = Column(JSON)  # AUC, R², etc.
    
    # Validation results
    calibration_plot_data = Column(JSON)
    distribution_data = Column(JSON)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())


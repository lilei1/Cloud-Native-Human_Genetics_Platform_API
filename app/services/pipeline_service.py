"""
Pipeline service for managing genomic analysis pipeline execution.
"""

import boto3
import structlog
from typing import Dict, Any, Optional
from datetime import datetime, timedelta
import asyncio

from app.core.config import settings
from app.models.run import Run, RunStatus
from app.schemas.status import PipelineStatus, StepProgress

logger = structlog.get_logger()

class PipelineService:
    """Service for managing pipeline execution."""
    
    def __init__(self):
        """Initialize pipeline service."""
        self.aws_batch = boto3.client(
            'batch',
            region_name=settings.AWS_REGION,
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY
        )
        
        self.step_functions = boto3.client(
            'stepfunctions',
            region_name=settings.AWS_REGION,
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY
        )
    
    async def submit_job(self, run: Run) -> str:
        """Submit a job to the pipeline."""
        try:
            logger.info("Submitting job to pipeline", run_id=run.run_id, pipeline_type=run.pipeline_type)
            
            # Determine pipeline workflow based on type
            workflow_definition = self._get_workflow_definition(run.pipeline_type)
            
            # Prepare job parameters
            job_params = self._prepare_job_parameters(run)
            
            # Submit to AWS Step Functions
            if settings.AWS_STEP_FUNCTIONS_ARN:
                response = self.step_functions.start_execution(
                    stateMachineArn=settings.AWS_STEP_FUNCTIONS_ARN,
                    name=f"{run.run_id}_{run.pipeline_type}",
                    input=job_params
                )
                
                run.aws_step_function_execution_arn = response['executionArn']
                run.status = RunStatus.PENDING
                run.mark_started()
                
                logger.info("Job submitted to Step Functions", 
                           run_id=run.run_id, 
                           execution_arn=response['executionArn'])
                
                return response['executionArn']
            
            # Fallback to AWS Batch
            else:
                response = self.aws_batch.submit_job(
                    jobName=f"{run.run_id}_{run.pipeline_type}",
                    jobQueue=settings.AWS_BATCH_JOB_QUEUE,
                    jobDefinition=self._get_job_definition(run.pipeline_type),
                    parameters=job_params
                )
                
                run.aws_batch_job_id = response['jobId']
                run.status = RunStatus.PENDING
                run.mark_started()
                
                logger.info("Job submitted to AWS Batch", 
                           run_id=run.run_id, 
                           job_id=response['jobId'])
                
                return response['jobId']
                
        except Exception as e:
            logger.error("Failed to submit job", run_id=run.run_id, error=str(e))
            run.mark_failed(f"Failed to submit job: {str(e)}")
            raise
    
    async def get_job_status(self, run: Run) -> PipelineStatus:
        """Get current job status from AWS."""
        try:
            if run.aws_step_function_execution_arn:
                return await self._get_step_function_status(run)
            elif run.aws_batch_job_id:
                return await self._get_batch_job_status(run)
            else:
                return self._get_local_status(run)
                
        except Exception as e:
            logger.error("Failed to get job status", run_id=run.run_id, error=str(e))
            return self._get_local_status(run)
    
    async def get_job_progress(self, run: Run) -> Dict[str, Any]:
        """Get detailed job progress information."""
        try:
            if run.aws_step_function_execution_arn:
                return await self._get_step_function_progress(run)
            elif run.aws_batch_job_id:
                return await self._get_batch_job_progress(run)
            else:
                return self._get_local_progress(run)
                
        except Exception as e:
            logger.error("Failed to get job progress", run_id=run.run_id, error=str(e))
            return self._get_local_progress(run)
    
    async def cancel_job(self, run: Run) -> bool:
        """Cancel a running job."""
        try:
            if run.aws_step_function_execution_arn:
                self.step_functions.stop_execution(
                    executionArn=run.aws_step_function_execution_arn,
                    cause="User requested cancellation"
                )
            elif run.aws_batch_job_id:
                self.aws_batch.terminate_job(
                    jobId=run.aws_batch_job_id,
                    reason="User requested cancellation"
                )
            
            logger.info("Job cancellation requested", run_id=run.run_id)
            return True
            
        except Exception as e:
            logger.error("Failed to cancel job", run_id=run.run_id, error=str(e))
            return False
    
    def _get_workflow_definition(self, pipeline_type: str) -> Dict[str, Any]:
        """Get workflow definition for pipeline type."""
        # This would contain the Step Functions workflow definition
        # For now, return a basic structure
        return {
            "pipeline_type": pipeline_type,
            "version": "1.0",
            "steps": self._get_pipeline_steps(pipeline_type)
        }
    
    def _get_pipeline_steps(self, pipeline_type: str) -> list:
        """Get pipeline steps based on type."""
        if pipeline_type == "qc":
            return [
                "sample_qc", "variant_qc", "imputation_qc", "harmonization"
            ]
        elif pipeline_type == "gwas":
            return [
                "qc", "gwas_analysis", "summary_stats", "visualization"
            ]
        elif pipeline_type == "fine_mapping":
            return [
                "qc", "gwas", "fine_mapping", "credible_sets"
            ]
        elif pipeline_type == "prs":
            return [
                "qc", "gwas", "prs_calculation", "validation"
            ]
        else:
            return ["qc", "analysis", "results"]
    
    def _prepare_job_parameters(self, run: Run) -> Dict[str, Any]:
        """Prepare job parameters for submission."""
        return {
            "run_id": run.run_id,
            "pipeline_type": run.pipeline_type.value,
            "pipeline_version": run.pipeline_version,
            "parameters": run.parameters,
            "input_files": run.input_files,
            "input_metadata": run.input_metadata,
            "s3_bucket": settings.AWS_S3_BUCKET,
            "timeout_hours": settings.PIPELINE_TIMEOUT_HOURS
        }
    
    def _get_job_definition(self, pipeline_type: str) -> str:
        """Get AWS Batch job definition for pipeline type."""
        # This would return the appropriate job definition ARN
        # For now, return a placeholder
        return f"genetics-pipeline-{pipeline_type}"
    
    async def _get_step_function_status(self, run: Run) -> PipelineStatus:
        """Get status from Step Functions."""
        response = self.step_functions.describe_execution(
            executionArn=run.aws_step_function_execution_arn
        )
        
        status = response['status']
        if status == 'RUNNING':
            run.status = RunStatus.RUNNING
        elif status == 'SUCCEEDED':
            run.status = RunStatus.COMPLETED
        elif status == 'FAILED':
            run.status = RunStatus.FAILED
        
        return PipelineStatus(
            run_id=run.run_id,
            pipeline_type=run.pipeline_type.value,
            pipeline_version=run.pipeline_version,
            overall_status=run.status,
            overall_progress=run.progress,
            current_step=run.current_step,
            steps=[]  # Would be populated from execution details
        )
    
    async def _get_batch_job_status(self, run: Run) -> PipelineStatus:
        """Get status from AWS Batch."""
        response = self.aws_batch.describe_jobs(jobs=[run.aws_batch_job_id])
        job = response['jobs'][0]
        
        status = job['status']
        if status == 'RUNNING':
            run.status = RunStatus.RUNNING
        elif status == 'SUCCEEDED':
            run.status = RunStatus.COMPLETED
        elif status == 'FAILED':
            run.status = RunStatus.FAILED
        
        return PipelineStatus(
            run_id=run.run_id,
            pipeline_type=run.pipeline_type.value,
            pipeline_version=run.pipeline_version,
            overall_status=run.status,
            overall_progress=run.progress,
            current_step=run.current_step,
            steps=[]
        )
    
    def _get_local_status(self, run: Run) -> PipelineStatus:
        """Get local status when AWS services are not available."""
        return PipelineStatus(
            run_id=run.run_id,
            pipeline_type=run.pipeline_type.value,
            pipeline_version=run.pipeline_version,
            overall_status=run.status,
            overall_progress=run.progress,
            current_step=run.current_step,
            steps=[]
        )
    
    async def _get_step_function_progress(self, run: Run) -> Dict[str, Any]:
        """Get progress from Step Functions."""
        # Implementation would parse execution history
        return {
            "estimated_completion": None,
            "steps_completed": 0,
            "total_steps": len(self._get_pipeline_steps(run.pipeline_type)),
            "current_step_progress": 0.0
        }
    
    async def _get_batch_job_progress(self, run: Run) -> Dict[str, Any]:
        """Get progress from AWS Batch."""
        # Implementation would parse job logs
        return {
            "estimated_completion": None,
            "steps_completed": 0,
            "total_steps": len(self._get_pipeline_steps(run.pipeline_type)),
            "current_step_progress": 0.0
        }
    
    def _get_local_progress(self, run: Run) -> Dict[str, Any]:
        """Get local progress information."""
        return {
            "estimated_completion": None,
            "steps_completed": 0,
            "total_steps": len(self._get_pipeline_steps(run.pipeline_type)),
            "current_step_progress": 0.0
        }


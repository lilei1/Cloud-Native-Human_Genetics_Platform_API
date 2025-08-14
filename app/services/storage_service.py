"""
Storage service for managing file uploads and S3 operations.
"""

import boto3
import structlog
from typing import Dict, Any, Optional
from fastapi import UploadFile
import uuid
import os

from app.core.config import settings

logger = structlog.get_logger()

class StorageService:
    """Service for managing file storage operations."""
    
    def __init__(self):
        """Initialize storage service."""
        self.s3_client = boto3.client(
            's3',
            region_name=settings.AWS_REGION,
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY
        )
        self.bucket_name = settings.AWS_S3_BUCKET
    
    async def upload_file(self, file: UploadFile, run_id: str) -> str:
        """Upload a file to S3."""
        try:
            # Generate unique file key
            file_extension = os.path.splitext(file.filename)[1]
            file_key = f"runs/{run_id}/inputs/{uuid.uuid4()}{file_extension}"
            
            # Upload to S3
            self.s3_client.upload_fileobj(
                file.file,
                self.bucket_name,
                file_key,
                ExtraArgs={
                    'ContentType': file.content_type,
                    'Metadata': {
                        'original_filename': file.filename,
                        'run_id': run_id,
                        'upload_timestamp': str(uuid.uuid4())
                    }
                }
            )
            
            # Generate S3 URL
            s3_url = f"s3://{self.bucket_name}/{file_key}"
            
            logger.info("File uploaded successfully", 
                       filename=file.filename, 
                       run_id=run_id, 
                       s3_url=s3_url)
            
            return s3_url
            
        except Exception as e:
            logger.error("Failed to upload file", 
                        filename=file.filename, 
                        run_id=run_id, 
                        error=str(e))
            raise
    
    async def download_file(self, s3_path: str, local_path: str) -> bool:
        """Download a file from S3."""
        try:
            # Extract bucket and key from S3 path
            if s3_path.startswith('s3://'):
                s3_path = s3_path[5:]
            
            bucket, key = s3_path.split('/', 1)
            
            # Download file
            self.s3_client.download_file(bucket, key, local_path)
            
            logger.info("File downloaded successfully", 
                       s3_path=s3_path, 
                       local_path=local_path)
            
            return True
            
        except Exception as e:
            logger.error("Failed to download file", 
                        s3_path=s3_path, 
                        local_path=local_path, 
                        error=str(e))
            return False
    
    async def delete_file(self, s3_path: str) -> bool:
        """Delete a file from S3."""
        try:
            # Extract bucket and key from S3 path
            if s3_path.startswith('s3://'):
                s3_path = s3_path[5:]
            
            bucket, key = s3_path.split('/', 1)
            
            # Delete file
            self.s3_client.delete_object(Bucket=bucket, Key=key)
            
            logger.info("File deleted successfully", s3_path=s3_path)
            
            return True
            
        except Exception as e:
            logger.error("Failed to delete file", s3_path=s3_path, error=str(e))
            return False
    
    async def get_file_info(self, s3_path: str) -> Optional[Dict[str, Any]]:
        """Get information about a file in S3."""
        try:
            # Extract bucket and key from S3 path
            if s3_path.startswith('s3://'):
                s3_path = s3_path[5:]
            
            bucket, key = s3_path.split('/', 1)
            
            # Get object info
            response = self.s3_client.head_object(Bucket=bucket, Key=key)
            
            return {
                'size_bytes': response['ContentLength'],
                'content_type': response.get('ContentType'),
                'last_modified': response['LastModified'],
                'metadata': response.get('Metadata', {})
            }
            
        except Exception as e:
            logger.error("Failed to get file info", s3_path=s3_path, error=str(e))
            return None
    
    async def generate_presigned_url(self, s3_path: str, expiration: int = 3600) -> Optional[str]:
        """Generate a presigned URL for file access."""
        try:
            # Extract bucket and key from S3 path
            if s3_path.startswith('s3://'):
                s3_path = s3_path[5:]
            
            bucket, key = s3_path.split('/', 1)
            
            # Generate presigned URL
            url = self.s3_client.generate_presigned_url(
                'get_object',
                Params={'Bucket': bucket, 'Key': key},
                ExpiresIn=expiration
            )
            
            logger.info("Presigned URL generated", s3_path=s3_path, expiration=expiration)
            
            return url
            
        except Exception as e:
            logger.error("Failed to generate presigned URL", s3_path=s3_path, error=str(e))
            return None
    
    async def list_run_files(self, run_id: str, prefix: str = "inputs") -> list:
        """List files for a specific run."""
        try:
            # List objects with prefix
            response = self.s3_client.list_objects_v2(
                Bucket=self.bucket_name,
                Prefix=f"runs/{run_id}/{prefix}/"
            )
            
            files = []
            if 'Contents' in response:
                for obj in response['Contents']:
                    files.append({
                        'key': obj['Key'],
                        'size_bytes': obj['Size'],
                        'last_modified': obj['LastModified'],
                        's3_url': f"s3://{self.bucket_name}/{obj['Key']}"
                    })
            
            logger.info("Files listed successfully", run_id=run_id, prefix=prefix, count=len(files))
            
            return files
            
        except Exception as e:
            logger.error("Failed to list run files", run_id=run_id, prefix=prefix, error=str(e))
            return []
    
    async def copy_file(self, source_path: str, destination_path: str) -> bool:
        """Copy a file within S3."""
        try:
            # Extract bucket and key from S3 paths
            if source_path.startswith('s3://'):
                source_path = source_path[5:]
            if destination_path.startswith('s3://'):
                destination_path = destination_path[5:]
            
            source_bucket, source_key = source_path.split('/', 1)
            dest_bucket, dest_key = destination_path.split('/', 1)
            
            # Copy object
            copy_source = {'Bucket': source_bucket, 'Key': source_key}
            self.s3_client.copy_object(
                CopySource=copy_source,
                Bucket=dest_bucket,
                Key=dest_key
            )
            
            logger.info("File copied successfully", 
                       source=source_path, 
                       destination=destination_path)
            
            return True
            
        except Exception as e:
            logger.error("Failed to copy file", 
                        source=source_path, 
                        destination=destination_path, 
                        error=str(e))
            return False


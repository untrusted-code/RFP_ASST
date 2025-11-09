"""
RFP Assistant - File Handler Utility

Utilities for handling file uploads, storage, and validation.
"""

from fastapi import UploadFile
from pathlib import Path
import os
import uuid
import shutil
import logging
from typing import Tuple, Optional

from config import settings

logger = logging.getLogger(__name__)


# ============================================================================
# FILE VALIDATION
# ============================================================================

def validate_file(file: UploadFile) -> Tuple[bool, Optional[str]]:
    """
    Validate uploaded file.
    
    Args:
        file: Uploaded file object
        
    Returns:
        tuple: (is_valid, error_message)
    """
    # Check file exists
    if not file or not file.filename:
        return False, "No file provided"
    
    # Get file extension
    file_ext = Path(file.filename).suffix.lower()
    
    # Check extension is allowed
    if file_ext not in settings.allowed_extensions_list:
        return False, f"File type '{file_ext}' not allowed. Allowed types: {', '.join(settings.allowed_extensions_list)}"
    
    # Check file size (if we can get it)
    # Note: UploadFile doesn't always have size available before reading
    # We'll check this after saving
    
    return True, None


# ============================================================================
# FILE STORAGE
# ============================================================================

async def save_upload_file(file: UploadFile) -> Tuple[str, str, int]:
    """
    Save uploaded file to disk.
    
    Args:
        file: Uploaded file object
        
    Returns:
        tuple: (file_path, file_type, file_size)
    """
    # Generate unique filename
    file_ext = Path(file.filename).suffix.lower()
    unique_filename = f"{uuid.uuid4()}{file_ext}"
    
    # Build full path
    upload_dir = Path(settings.upload_dir)
    upload_dir.mkdir(parents=True, exist_ok=True)
    
    file_path = upload_dir / unique_filename
    
    # Save file
    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Get file size
        file_size = os.path.getsize(file_path)
        
        # Validate file size
        if file_size > settings.max_file_size:
            # Delete the file
            os.remove(file_path)
            raise ValueError(
                f"File size ({file_size} bytes) exceeds maximum allowed "
                f"({settings.max_file_size} bytes)"
            )
        
        logger.info(f"Saved file: {file_path} ({file_size} bytes)")
        
        return str(file_path), file_ext, file_size
        
    except Exception as e:
        logger.error(f"Error saving file: {e}")
        # Clean up if file was partially saved
        if file_path.exists():
            os.remove(file_path)
        raise


def get_file_path(filename: str, directory: str = "uploads") -> Path:
    """
    Get full path for a filename.
    
    Args:
        filename: Name of the file
        directory: Directory name ("uploads" or "exports")
        
    Returns:
        Path: Full file path
    """
    if directory == "uploads":
        base_dir = Path(settings.upload_dir)
    elif directory == "exports":
        base_dir = Path(settings.export_dir)
    else:
        raise ValueError(f"Unknown directory: {directory}")
    
    return base_dir / filename


def delete_file(file_path: str) -> bool:
    """
    Delete a file from disk.
    
    Args:
        file_path: Path to file to delete
        
    Returns:
        bool: True if deleted successfully
    """
    try:
        path = Path(file_path)
        if path.exists():
            os.remove(path)
            logger.info(f"Deleted file: {file_path}")
            return True
        else:
            logger.warning(f"File not found for deletion: {file_path}")
            return False
    except Exception as e:
        logger.error(f"Error deleting file {file_path}: {e}")
        return False


# ============================================================================
# FILE INFO
# ============================================================================

def get_file_info(file_path: str) -> dict:
    """
    Get information about a file.
    
    Args:
        file_path: Path to file
        
    Returns:
        dict: File information
    """
    path = Path(file_path)
    
    if not path.exists():
        return {
            "exists": False,
            "path": str(path),
        }
    
    stat = path.stat()
    
    return {
        "exists": True,
        "path": str(path),
        "filename": path.name,
        "extension": path.suffix,
        "size": stat.st_size,
        "created": stat.st_ctime,
        "modified": stat.st_mtime,
    }


# ============================================================================
# DIRECTORY MANAGEMENT
# ============================================================================

def ensure_directories() -> None:
    """Ensure all required directories exist."""
    directories = [
        settings.upload_dir,
        settings.export_dir,
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        logger.info(f"Ensured directory exists: {directory}")


def cleanup_old_files(directory: str, days: int = 30) -> int:
    """
    Clean up old files from a directory.
    
    Args:
        directory: Directory to clean
        days: Delete files older than this many days
        
    Returns:
        int: Number of files deleted
    """
    import time
    
    path = Path(directory)
    if not path.exists():
        return 0
    
    current_time = time.time()
    cutoff_time = current_time - (days * 24 * 60 * 60)
    
    deleted_count = 0
    
    for file in path.iterdir():
        if file.is_file():
            file_mtime = file.stat().st_mtime
            if file_mtime < cutoff_time:
                try:
                    os.remove(file)
                    deleted_count += 1
                    logger.info(f"Deleted old file: {file}")
                except Exception as e:
                    logger.error(f"Error deleting old file {file}: {e}")
    
    logger.info(f"Cleaned up {deleted_count} old files from {directory}")
    
    return deleted_count

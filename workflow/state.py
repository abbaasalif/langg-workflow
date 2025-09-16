"""
State management for the LangGraph workflow
"""
from typing import TypedDict, List, Dict, Any, Optional
from pydantic import BaseModel


class ReportInfo(BaseModel):
    """Information about a report file"""
    filename: str
    file_path: str
    file_type: str
    creation_date: str
    size: int
    target_folder: Optional[str] = None
    upload_status: str = "pending"


class FolderRule(BaseModel):
    """Rule for folder organization"""
    condition: str
    target_folder: str
    priority: int = 1


class UploadPlan(BaseModel):
    """Plan for uploading files"""
    reports: List[ReportInfo]
    folder_rules: List[FolderRule]
    execution_order: List[str]


class UploadResult(BaseModel):
    """Result of an upload operation"""
    filename: str
    success: bool
    file_id: Optional[str] = None
    folder_id: Optional[str] = None
    error_message: Optional[str] = None


class WorkflowState(TypedDict):
    """Main state for the LangGraph workflow"""
    # Input data
    process_document_path: str
    reports_directory: str
    
    # Parsed data
    process_document_text: str
    folder_rules: List[FolderRule]
    reports: List[ReportInfo]
    
    # Planning
    upload_plan: Optional[UploadPlan]
    
    # Authentication
    gdrive_service: Optional[Any]
    auth_successful: bool
    
    # Execution
    created_folders: List[str]
    upload_results: List[UploadResult]
    
    # Status and errors
    current_step: str
    errors: List[str]
    warnings: List[str]
    
    # Configuration
    config: Dict[str, Any]

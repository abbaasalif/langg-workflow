"""
State management for the LangGraph workflow
"""
from typing import TypedDict, List, Dict, Any, Optional


class WorkflowState(TypedDict):
    """Main state for the LangGraph workflow"""
    # Input data
    process_document_path: str
    reports_directory: str
    
    # Status and errors
    current_step: str
    errors: List[str]
    warnings: List[str]
    
    # Configuration
    config: Dict[str, Any]
    
    # Planner result (optional)
    planner_result: Optional[Dict[str, Any]]
    upload_summary: Optional[Dict[str, Any]]

"""
Utility functions for the workflow
"""
import os
import json
from typing import Dict, Any, List
from datetime import datetime


def save_workflow_log(state: Dict[str, Any], log_file: str = "workflow_log.json") -> None:
    """Save workflow execution log"""
    log_data = {
        "timestamp": datetime.now().isoformat(),
        "current_step": state.get("current_step", "unknown"),
        "errors": state.get("errors", []),
        "warnings": state.get("warnings", []),
        "upload_summary": state.get("upload_summary", {}),
        "created_folders": state.get("created_folders", []),
        "upload_results": [
            {
                "filename": r.filename,
                "success": r.success,
                "error_message": r.error_message
            } for r in state.get("upload_results", [])
        ]
    }
    
    with open(log_file, 'w') as f:
        json.dump(log_data, f, indent=2)


def load_config(config_file: str = "config/settings.json") -> Dict[str, Any]:
    """Load configuration from file"""
    if os.path.exists(config_file):
        with open(config_file, 'r') as f:
            return json.load(f)
    else:
        # Return default configuration
        return {
            "process_document_path": "data/process_document.pdf",
            "reports_directory": "data/reports",
            "credentials_path": "config/credentials.json",
            "token_path": "tokens/token.pickle",
            "log_file": "workflow_log.json"
        }


def create_sample_config() -> None:
    """Create sample configuration file"""
    config = {
        "process_document_path": "data/process_document.pdf",
        "reports_directory": "data/reports",
        "credentials_path": "config/credentials.json",
        "token_path": "tokens/token.pickle",
        "log_file": "workflow_log.json",
        "google_drive": {
            "root_folder": "LangGraph Reports",
            "backup_enabled": True,
            "overwrite_existing": False
        },
        "upload_settings": {
            "max_file_size_mb": 100,
            "allowed_extensions": [".pdf", ".png", ".jpg", ".jpeg", ".gif", ".py", ".ipynb"],
            "retry_attempts": 3
        }
    }
    
    os.makedirs("config", exist_ok=True)
    with open("config/settings.json", 'w') as f:
        json.dump(config, f, indent=2)
    
    print("✅ Created sample configuration file: config/settings.json")


def validate_environment() -> List[str]:
    """Validate that all required files and directories exist"""
    errors = []
    
    # Check required directories
    required_dirs = ["data", "data/reports", "config", "tokens"]
    for dir_path in required_dirs:
        if not os.path.exists(dir_path):
            errors.append(f"Required directory missing: {dir_path}")
    
    # Check for credentials file
    if not os.path.exists("config/credentials.json"):
        errors.append("Google OAuth2 credentials file missing: config/credentials.json")
    
    return errors


def print_workflow_status(state: Dict[str, Any]) -> None:
    """Print current workflow status"""
    print("\n" + "="*50)
    print("📊 WORKFLOW STATUS")
    print("="*50)
    print(f"Current Step: {state.get('current_step', 'Not started')}")
    print(f"Authentication: {'✅ Success' if state.get('auth_successful') else '❌ Failed'}")
    print(f"Reports Found: {len(state.get('reports', []))}")
    print(f"Folder Rules: {len(state.get('folder_rules', []))}")
    print(f"Created Folders: {len(state.get('created_folders', []))}")
    print(f"Upload Results: {len(state.get('upload_results', []))}")
    
    if state.get('errors'):
        print(f"\n❌ Errors ({len(state['errors'])}):")
        for error in state['errors']:
            print(f"   - {error}")
    
    if state.get('warnings'):
        print(f"\n⚠️  Warnings ({len(state['warnings'])}):")
        for warning in state['warnings']:
            print(f"   - {warning}")
    
    print("="*50)

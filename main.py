"""
Main entry point for the LangGraph Google Drive Upload Workflow
"""
import os
import sys
from typing import Dict, Any
from langgraph.graph import StateGraph, END

from workflow.state import WorkflowState
from workflow.nodes import (
    document_parser_node,
    report_analyzer_node,
    upload_planner_node,
    gdrive_authenticator_node,
    folder_manager_node,
    file_uploader_node,
    upload_validator_node
)
from workflow.utils import load_config, validate_environment, print_workflow_status, save_workflow_log


def create_workflow() -> StateGraph:
    """Create the LangGraph workflow"""
    print("🔧 Creating LangGraph workflow...")
    
    # Create the workflow graph
    workflow = StateGraph(WorkflowState)
    
    # Add nodes
    workflow.add_node("document_parser", document_parser_node)
    workflow.add_node("report_analyzer", report_analyzer_node)
    workflow.add_node("upload_planner", upload_planner_node)
    workflow.add_node("gdrive_authenticator", gdrive_authenticator_node)
    workflow.add_node("folder_manager", folder_manager_node)
    workflow.add_node("file_uploader", file_uploader_node)
    workflow.add_node("upload_validator", upload_validator_node)
    
    # Define the workflow edges
    workflow.set_entry_point("document_parser")
    
    workflow.add_edge("document_parser", "report_analyzer")
    workflow.add_edge("report_analyzer", "upload_planner")
    workflow.add_edge("upload_planner", "gdrive_authenticator")
    workflow.add_edge("gdrive_authenticator", "folder_manager")
    workflow.add_edge("folder_manager", "file_uploader")
    workflow.add_edge("file_uploader", "upload_validator")
    workflow.add_edge("upload_validator", END)
    
    # Compile the workflow (without checkpointer for simplicity)
    app = workflow.compile()
    
    print("✅ Workflow created successfully")
    return app


def run_workflow(config: Dict[str, Any]) -> Dict[str, Any]:
    """Run the complete workflow"""
    print("🚀 Starting LangGraph Google Drive Upload Workflow")
    print("=" * 60)
    
    # Create workflow
    app = create_workflow()
    
    # Initialize state
    initial_state = {
        "process_document_path": config["process_document_path"],
        "reports_directory": config["reports_directory"],
        "current_step": "starting",
        "errors": [],
        "warnings": [],
        "config": config
    }
    
    try:
        # Run the workflow
        print("🔄 Executing workflow...")
        final_state = app.invoke(initial_state)
        
        # Print final status
        print_workflow_status(final_state)
        
        # Save workflow log
        save_workflow_log(final_state, config.get("log_file", "workflow_log.json"))
        
        return final_state
        
    except Exception as e:
        error_msg = f"Workflow execution failed: {str(e)}"
        print(f"❌ {error_msg}")
        
        error_state = {
            **initial_state,
            "current_step": "error",
            "errors": [error_msg]
        }
        
        save_workflow_log(error_state, config.get("log_file", "workflow_log.json"))
        return error_state


def main():
    """Main entry point"""
    print("🎯 LangGraph Google Drive Upload Workflow")
    print("=" * 50)
    
    # Load configuration
    try:
        config = load_config()
        print("✅ Configuration loaded successfully")
    except Exception as e:
        print(f"❌ Error loading configuration: {e}")
        print("Creating default configuration...")
        from workflow.utils import create_sample_config
        create_sample_config()
        config = load_config()
    
    # Validate environment
    print("\n🔍 Validating environment...")
    errors = validate_environment()
    
    if errors:
        print("❌ Environment validation failed:")
        for error in errors:
            print(f"   - {error}")
        print("\nPlease fix the above issues before running the workflow.")
        return 1
    
    print("✅ Environment validation passed")
    
    # Check for credentials file
    if not os.path.exists(config["credentials_path"]):
        print(f"\n⚠️  OAuth2 credentials file not found: {config['credentials_path']}")
        print("Please follow these steps to set up Google Drive authentication:")
        print("1. Go to Google Cloud Console (https://console.cloud.google.com/)")
        print("2. Create a new project or select existing one")
        print("3. Enable Google Drive API")
        print("4. Create OAuth2 credentials (Desktop application)")
        print("5. Download the credentials.json file")
        print("6. Place it in the config/ directory")
        print("\nFor detailed instructions, see the README.md file.")
        return 1
    
    # Run the workflow
    try:
        final_state = run_workflow(config)
        
        if final_state.get("current_step") == "completed":
            print("\n🎉 Workflow completed successfully!")
            return 0
        else:
            print("\n❌ Workflow completed with errors")
            return 1
            
    except KeyboardInterrupt:
        print("\n⏹️  Workflow interrupted by user")
        return 1
    except Exception as e:
        print(f"\n💥 Unexpected error: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())

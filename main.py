"""
Main entry point for the LLM Planner Agent Google Drive Upload Workflow
"""
import os
import sys
from typing import Dict, Any
from langgraph.graph import StateGraph, END

from workflow.state import WorkflowState
from workflow.planner_agent import PlannerAgent
from workflow.utils import load_config, validate_environment, print_workflow_status, save_workflow_log


def planner_agent_node(state: WorkflowState) -> Dict[str, Any]:
    """LLM Planner Agent node that executes the complete workflow"""
    print("🧠 LLM Planner Agent executing workflow...")
    
    try:
        # Create planner agent
        planner = PlannerAgent()
        
        # Execute workflow
        result = planner.execute_workflow(
            state["process_document_path"],
            state["reports_directory"]
        )
        
        if result["success"]:
            print("✅ LLM Planner Agent completed workflow successfully")
            return {
                "current_step": "completed",
                "planner_result": result,
                "upload_summary": result.get("summary", {}),
                "errors": [],
                "warnings": []
            }
        else:
            error_msg = f"LLM Planner Agent failed: {result.get('error', 'Unknown error')}"
            print(f"❌ {error_msg}")
            return {
                "current_step": "error",
                "errors": [error_msg],
                "planner_result": result
            }
            
    except Exception as e:
        error_msg = f"LLM Planner Agent execution failed: {str(e)}"
        print(f"❌ {error_msg}")
        return {
            "current_step": "error",
            "errors": [error_msg]
        }


def create_workflow() -> StateGraph:
    """Create the simplified LangGraph workflow with LLM Planner Agent"""
    print("🔧 Creating LLM Planner Agent workflow...")
    
    # Create the workflow graph
    workflow = StateGraph(WorkflowState)
    
    # Add the single planner agent node
    workflow.add_node("planner_agent", planner_agent_node)
    
    # Define the workflow
    workflow.set_entry_point("planner_agent")
    workflow.add_edge("planner_agent", END)
    
    # Compile the workflow
    app = workflow.compile()
    
    print("✅ LLM Planner Agent workflow created successfully")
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
    print("🎯 LLM Planner Agent Google Drive Upload Workflow")
    print("=" * 60)
    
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

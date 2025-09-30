"""
LLM Planner Agent with Function Calling Capabilities
"""
import os
import json
from typing import Dict, Any, List, Optional
from openai import OpenAI
from dotenv import load_dotenv

from .tools import WorkflowTools

# Load environment variables
load_dotenv()


class PlannerAgent:
    """LLM-powered planner agent that can call functions to execute workflow tasks"""
    
    def __init__(self, model: str = "gpt-4o-mini", temperature: float = 0.1):
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.model = model
        self.temperature = temperature
        self.tools = WorkflowTools()
        self.conversation_history = []
    
    def get_available_functions(self) -> List[Dict[str, Any]]:
        """Define the functions available to the LLM"""
        return [
            {
                "name": "read_process_document",
                "description": "Read and extract text from the process document PDF",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "document_path": {
                            "type": "string",
                            "description": "Path to the process document PDF file"
                        }
                    },
                    "required": ["document_path"]
                }
            },
            {
                "name": "scan_reports_directory",
                "description": "Scan the reports directory and return file information",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "reports_dir": {
                            "type": "string",
                            "description": "Path to the reports directory"
                        }
                    },
                    "required": ["reports_dir"]
                }
            },
            {
                "name": "authenticate_google_drive",
                "description": "Authenticate with Google Drive API",
                "parameters": {
                    "type": "object",
                    "properties": {},
                    "required": []
                }
            },
            {
                "name": "create_folder",
                "description": "Create a folder in Google Drive",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "folder_path": {
                            "type": "string",
                            "description": "Path of the folder to create (e.g., 'Reports/2024/09')"
                        }
                    },
                    "required": ["folder_path"]
                }
            },
            {
                "name": "upload_file",
                "description": "Upload a file to Google Drive",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "file_path": {
                            "type": "string",
                            "description": "Local path to the file to upload"
                        },
                        "target_folder": {
                            "type": "string",
                            "description": "Target folder path in Google Drive"
                        },
                        "filename": {
                            "type": "string",
                            "description": "Name for the file in Google Drive"
                        }
                    },
                    "required": ["file_path", "target_folder", "filename"]
                }
            },
            {
                "name": "get_upload_summary",
                "description": "Get summary of upload results",
                "parameters": {
                    "type": "object",
                    "properties": {},
                    "required": []
                }
            }
        ]
    
    def execute_workflow(self, process_document_path: str, reports_directory: str) -> Dict[str, Any]:
        """Execute the complete workflow using LLM planning and function calling"""
        print("🧠 LLM Planner Agent starting workflow execution...")
        
        # Initial system prompt
        system_prompt = """You are an intelligent workflow planner for Google Drive file uploads. 
        Your task is to analyze a process document, understand the file organization rules, 
        and execute a complete upload workflow using the available functions.
        
        Available functions:
        - read_process_document: Read the process document to understand rules
        - scan_reports_directory: Get information about files to upload
        - authenticate_google_drive: Set up Google Drive authentication
        - create_folder: Create folders in Google Drive
        - upload_file: Upload files to Google Drive
        - get_upload_summary: Get final results summary
        
        Workflow steps:
        1. Read and analyze the process document
        2. Scan the reports directory
        3. Authenticate with Google Drive
        4. Create necessary folders based on the rules
        5. Upload files to appropriate folders
        6. Get and report the final summary
        
        Be intelligent about:
        - Understanding folder organization rules from the document
        - Categorizing files based on their names, types, and dates
        - Creating logical folder structures
        - Handling errors gracefully
        - Providing clear progress updates
        
        Always call functions to execute actions rather than just planning."""
        
        # Initial user message
        user_message = f"""Please execute the Google Drive upload workflow:

Process Document: {process_document_path}
Reports Directory: {reports_directory}

Start by reading the process document to understand the organization rules, then proceed with the complete workflow."""
        
        # Initialize conversation
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message}
        ]
        
        # Execute the conversation with function calling
        try:
            final_result = self._execute_conversation(messages)
            return final_result
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "message": "Workflow execution failed"
            }
    
    def _execute_conversation(self, messages: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Execute conversation with function calling"""
        max_iterations = 20  # Prevent infinite loops
        iteration = 0
        
        while iteration < max_iterations:
            iteration += 1
            print(f"🔄 LLM Planning iteration {iteration}...")
            
            # Get LLM response
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                tools=[{"type": "function", "function": func} for func in self.get_available_functions()],
                tool_choice="auto",
                temperature=self.temperature
            )
            
            message = response.choices[0].message
            messages.append(message)
            
            # Check if LLM wants to call functions
            if message.tool_calls:
                print(f"🔧 LLM calling {len(message.tool_calls)} function(s)...")
                
                # Execute function calls
                for tool_call in message.tool_calls:
                    function_name = tool_call.function.name
                    function_args = json.loads(tool_call.function.arguments)
                    
                    print(f"   📞 Calling {function_name} with args: {function_args}")
                    
                    # Call the function
                    if hasattr(self.tools, function_name):
                        result = getattr(self.tools, function_name)(**function_args)
                        print(f"   ✅ Result: {result.get('message', 'Success')}")
                    else:
                        result = {
                            "success": False,
                            "error": f"Function {function_name} not found",
                            "message": f"Unknown function: {function_name}"
                        }
                        print(f"   ❌ Error: {result['error']}")
                    
                    # Add function result to conversation
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": json.dumps(result)
                    })
            else:
                # No more function calls, workflow is complete
                print("✅ LLM workflow planning complete!")
                break
        
        # Get final summary
        final_summary = self.tools.get_upload_summary()
        
        return {
            "success": True,
            "message": "Workflow execution completed",
            "summary": final_summary,
            "iterations": iteration,
            "conversation_length": len(messages)
        }
    
    def get_conversation_history(self) -> List[Dict[str, Any]]:
        """Get the conversation history"""
        return self.conversation_history
    
    def reset_conversation(self):
        """Reset the conversation history"""
        self.conversation_history = []
        self.tools = WorkflowTools()  # Reset tools state

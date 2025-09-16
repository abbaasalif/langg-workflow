"""
LangGraph workflow nodes for Google Drive upload process
"""
import os
import re
import json
from datetime import datetime
from typing import Dict, Any, List
import PyPDF2
from googleapiclient.errors import HttpError

from .state import WorkflowState, ReportInfo, FolderRule, UploadPlan, UploadResult
from auth.oauth_manager import OAuthManager


def document_parser_node(state: WorkflowState) -> Dict[str, Any]:
    """Parse the process document PDF and extract folder rules"""
    print("📄 Parsing process document...")
    
    try:
        # Read PDF document
        with open(state["process_document_path"], 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text()
        
        # Parse folder rules from text
        folder_rules = parse_folder_rules(text)
        
        print(f"✅ Parsed {len(folder_rules)} folder rules from process document")
        
        return {
            "process_document_text": text,
            "folder_rules": folder_rules,
            "current_step": "document_parsed"
        }
        
    except Exception as e:
        error_msg = f"Error parsing process document: {str(e)}"
        print(f"❌ {error_msg}")
        return {
            "errors": state.get("errors", []) + [error_msg],
            "current_step": "error"
        }


def parse_folder_rules(text: str) -> List[FolderRule]:
    """Extract folder rules from process document text"""
    rules = []
    
    # Look for patterns like "Reports with date go to /Reports/YYYY/MM/"
    date_pattern = r"reports?\s+with\s+date.*?go\s+to\s+([^\s]+)"
    matches = re.findall(date_pattern, text.lower())
    for match in matches:
        rules.append(FolderRule(
            condition="contains_date",
            target_folder=match.strip("/"),
            priority=1
        ))
    
    # Look for chart rules
    chart_pattern = r"charts?\s+go\s+to\s+([^\s]+)"
    matches = re.findall(chart_pattern, text.lower())
    for match in matches:
        rules.append(FolderRule(
            condition="is_chart",
            target_folder=match.strip("/"),
            priority=2
        ))
    
    # Look for PDF rules
    pdf_pattern = r"pdf.*?reports?\s+go\s+to\s+([^\s]+)"
    matches = re.findall(pdf_pattern, text.lower())
    for match in matches:
        rules.append(FolderRule(
            condition="is_pdf",
            target_folder=match.strip("/"),
            priority=3
        ))
    
    # Default rule if no specific rules found
    if not rules:
        rules.append(FolderRule(
            condition="default",
            target_folder="Reports",
            priority=99
        ))
    
    return rules


def report_analyzer_node(state: WorkflowState) -> Dict[str, Any]:
    """Analyze reports directory and extract file information"""
    print("🔍 Analyzing reports directory...")
    
    try:
        reports_dir = state["reports_directory"]
        reports = []
        
        if not os.path.exists(reports_dir):
            raise FileNotFoundError(f"Reports directory not found: {reports_dir}")
        
        # Scan for files
        for filename in os.listdir(reports_dir):
            file_path = os.path.join(reports_dir, filename)
            if os.path.isfile(file_path):
                file_info = analyze_file(file_path, filename)
                reports.append(file_info)
        
        print(f"✅ Found {len(reports)} reports to process")
        
        return {
            "reports": reports,
            "current_step": "reports_analyzed"
        }
        
    except Exception as e:
        error_msg = f"Error analyzing reports: {str(e)}"
        print(f"❌ {error_msg}")
        return {
            "errors": state.get("errors", []) + [error_msg],
            "current_step": "error"
        }


def analyze_file(file_path: str, filename: str) -> ReportInfo:
    """Analyze individual file and extract metadata"""
    file_stat = os.stat(file_path)
    file_ext = os.path.splitext(filename)[1].lower()
    
    # Determine file type
    if file_ext in ['.png', '.jpg', '.jpeg', '.gif']:
        file_type = "image"
    elif file_ext == '.pdf':
        file_type = "pdf"
    elif file_ext in ['.py', '.ipynb']:
        file_type = "chart_source"
    else:
        file_type = "unknown"
    
    # Extract date from filename if present
    date_match = re.search(r'(\d{4}[-_]\d{2}[-_]\d{2})', filename)
    creation_date = date_match.group(1) if date_match else datetime.now().strftime("%Y-%m-%d")
    
    return ReportInfo(
        filename=filename,
        file_path=file_path,
        file_type=file_type,
        creation_date=creation_date,
        size=file_stat.st_size
    )


def upload_planner_node(state: WorkflowState) -> Dict[str, Any]:
    """Plan the upload strategy based on folder rules and reports"""
    print("📋 Planning upload strategy...")
    
    try:
        reports = state["reports"]
        folder_rules = state["folder_rules"]
        
        # Apply rules to determine target folders
        for report in reports:
            report.target_folder = determine_target_folder(report, folder_rules)
        
        # Create upload plan
        upload_plan = UploadPlan(
            reports=reports,
            folder_rules=folder_rules,
            execution_order=[r.filename for r in reports]
        )
        
        print(f"✅ Created upload plan for {len(reports)} files")
        
        return {
            "upload_plan": upload_plan,
            "current_step": "upload_planned"
        }
        
    except Exception as e:
        error_msg = f"Error planning upload: {str(e)}"
        print(f"❌ {error_msg}")
        return {
            "errors": state.get("errors", []) + [error_msg],
            "current_step": "error"
        }


def determine_target_folder(report: ReportInfo, rules: List[FolderRule]) -> str:
    """Determine target folder for a report based on rules"""
    # Sort rules by priority
    sorted_rules = sorted(rules, key=lambda x: x.priority)
    
    for rule in sorted_rules:
        if rule.condition == "contains_date" and re.search(r'\d{4}[-_]\d{2}[-_]\d{2}', report.filename):
            # Extract date and format folder path
            date_match = re.search(r'(\d{4})[-_](\d{2})[-_](\d{2})', report.filename)
            if date_match:
                year, month, day = date_match.groups()
                return f"{rule.target_folder}/{year}/{month}"
        
        elif rule.condition == "is_chart" and report.file_type in ["image", "chart_source"]:
            return rule.target_folder
        
        elif rule.condition == "is_pdf" and report.file_type == "pdf":
            return rule.target_folder
        
        elif rule.condition == "default":
            return rule.target_folder
    
    return "Reports"  # Fallback


def gdrive_authenticator_node(state: WorkflowState) -> Dict[str, Any]:
    """Authenticate with Google Drive"""
    print("🔐 Authenticating with Google Drive...")
    
    try:
        oauth_manager = OAuthManager()
        service = oauth_manager.authenticate()
        
        # Test connection
        if oauth_manager.test_connection():
            print("✅ Google Drive authentication successful")
            return {
                "gdrive_service": service,
                "auth_successful": True,
                "current_step": "authenticated"
            }
        else:
            raise Exception("Authentication test failed")
            
    except Exception as e:
        error_msg = f"Google Drive authentication failed: {str(e)}"
        print(f"❌ {error_msg}")
        return {
            "errors": state.get("errors", []) + [error_msg],
            "auth_successful": False,
            "current_step": "error"
        }


def folder_manager_node(state: WorkflowState) -> Dict[str, Any]:
    """Create necessary folders in Google Drive"""
    print("📁 Managing Google Drive folders...")
    
    try:
        service = state["gdrive_service"]
        upload_plan = state["upload_plan"]
        created_folders = []
        
        # Get unique folder paths
        folder_paths = set()
        for report in upload_plan.reports:
            if report.target_folder:
                folder_paths.add(report.target_folder)
        
        # Create folders
        for folder_path in folder_paths:
            folder_id = create_folder_hierarchy(service, folder_path)
            if folder_id:
                created_folders.append(folder_path)
        
        print(f"✅ Created {len(created_folders)} folder structures")
        
        return {
            "created_folders": created_folders,
            "current_step": "folders_created"
        }
        
    except Exception as e:
        error_msg = f"Error managing folders: {str(e)}"
        print(f"❌ {error_msg}")
        return {
            "errors": state.get("errors", []) + [error_msg],
            "current_step": "error"
        }


def create_folder_hierarchy(service, folder_path: str) -> str:
    """Create folder hierarchy in Google Drive"""
    folder_parts = folder_path.split('/')
    parent_id = 'root'
    
    for folder_name in folder_parts:
        if not folder_name:
            continue
            
        # Check if folder exists
        query = f"name='{folder_name}' and parents in '{parent_id}' and mimeType='application/vnd.google-apps.folder' and trashed=false"
        results = service.files().list(q=query).execute()
        
        if results['files']:
            parent_id = results['files'][0]['id']
        else:
            # Create folder
            folder_metadata = {
                'name': folder_name,
                'mimeType': 'application/vnd.google-apps.folder',
                'parents': [parent_id]
            }
            folder = service.files().create(body=folder_metadata, fields='id').execute()
            parent_id = folder['id']
    
    return parent_id


def file_uploader_node(state: WorkflowState) -> Dict[str, Any]:
    """Upload files to Google Drive"""
    print("📤 Uploading files to Google Drive...")
    
    try:
        service = state["gdrive_service"]
        upload_plan = state["upload_plan"]
        upload_results = []
        
        for report in upload_plan.reports:
            result = upload_single_file(service, report)
            upload_results.append(result)
            
            if result.success:
                print(f"✅ Uploaded: {report.filename}")
            else:
                print(f"❌ Failed to upload: {report.filename} - {result.error_message}")
        
        successful_uploads = sum(1 for r in upload_results if r.success)
        print(f"✅ Uploaded {successful_uploads}/{len(upload_results)} files successfully")
        
        return {
            "upload_results": upload_results,
            "current_step": "files_uploaded"
        }
        
    except Exception as e:
        error_msg = f"Error uploading files: {str(e)}"
        print(f"❌ {error_msg}")
        return {
            "errors": state.get("errors", []) + [error_msg],
            "current_step": "error"
        }


def upload_single_file(service, report: ReportInfo) -> UploadResult:
    """Upload a single file to Google Drive"""
    try:
        # Get folder ID for target folder
        folder_id = get_folder_id(service, report.target_folder)
        
        # Prepare file metadata
        file_metadata = {
            'name': report.filename,
            'parents': [folder_id] if folder_id else []
        }
        
        # Upload file
        media = service.files().create(
            body=file_metadata,
            media_body=report.file_path,
            fields='id'
        ).execute()
        
        return UploadResult(
            filename=report.filename,
            success=True,
            file_id=media['id'],
            folder_id=folder_id
        )
        
    except Exception as e:
        return UploadResult(
            filename=report.filename,
            success=False,
            error_message=str(e)
        )


def get_folder_id(service, folder_path: str) -> str:
    """Get folder ID for a given folder path"""
    if not folder_path:
        return None
        
    folder_parts = folder_path.split('/')
    parent_id = 'root'
    
    for folder_name in folder_parts:
        if not folder_name:
            continue
            
        query = f"name='{folder_name}' and parents in '{parent_id}' and mimeType='application/vnd.google-apps.folder' and trashed=false"
        results = service.files().list(q=query).execute()
        
        if results['files']:
            parent_id = results['files'][0]['id']
        else:
            return None
    
    return parent_id


def upload_validator_node(state: WorkflowState) -> Dict[str, Any]:
    """Validate upload results and generate summary"""
    print("✅ Validating upload results...")
    
    try:
        upload_results = state["upload_results"]
        
        successful_uploads = [r for r in upload_results if r.success]
        failed_uploads = [r for r in upload_results if not r.success]
        
        # Generate summary
        summary = {
            "total_files": len(upload_results),
            "successful_uploads": len(successful_uploads),
            "failed_uploads": len(failed_uploads),
            "success_rate": len(successful_uploads) / len(upload_results) * 100 if upload_results else 0
        }
        
        print(f"📊 Upload Summary:")
        print(f"   Total files: {summary['total_files']}")
        print(f"   Successful: {summary['successful_uploads']}")
        print(f"   Failed: {summary['failed_uploads']}")
        print(f"   Success rate: {summary['success_rate']:.1f}%")
        
        if failed_uploads:
            print("❌ Failed uploads:")
            for result in failed_uploads:
                print(f"   - {result.filename}: {result.error_message}")
        
        return {
            "current_step": "completed",
            "upload_summary": summary
        }
        
    except Exception as e:
        error_msg = f"Error validating uploads: {str(e)}"
        print(f"❌ {error_msg}")
        return {
            "errors": state.get("errors", []) + [error_msg],
            "current_step": "error"
        }

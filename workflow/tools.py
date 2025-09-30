"""
Function tools that the LLM planner can call to execute actions
"""
import os
import json
import re
from datetime import datetime
from typing import Dict, Any, List, Optional
import PyPDF2
from googleapiclient.errors import HttpError

# No longer importing unused state classes
from auth.oauth_manager import OAuthManager


class WorkflowTools:
    """Tools that the LLM planner can call to execute workflow actions"""
    
    def __init__(self):
        self.gdrive_service = None
        self.created_folders = []
        self.upload_results = []
    
    def read_process_document(self, document_path: str) -> Dict[str, Any]:
        """Read and extract text from the process document PDF"""
        try:
            with open(document_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text = ""
                for page in pdf_reader.pages:
                    text += page.extract_text()
            
            return {
                "success": True,
                "text": text,
                "message": f"Successfully read process document: {document_path}"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "message": f"Failed to read process document: {document_path}"
            }
    
    def scan_reports_directory(self, reports_dir: str) -> Dict[str, Any]:
        """Scan the reports directory and return file information"""
        try:
            if not os.path.exists(reports_dir):
                return {
                    "success": False,
                    "error": f"Directory not found: {reports_dir}",
                    "message": f"Reports directory does not exist: {reports_dir}"
                }
            
            reports = []
            for filename in os.listdir(reports_dir):
                file_path = os.path.join(reports_dir, filename)
                if os.path.isfile(file_path):
                    file_info = self._analyze_file(file_path, filename)
                    # Add target_folder field (will be set by LLM later)
                    file_info["target_folder"] = None
                    reports.append(file_info)
            
            return {
                "success": True,
                "reports": reports,
                "count": len(reports),
                "message": f"Found {len(reports)} files in {reports_dir}"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "message": f"Failed to scan reports directory: {reports_dir}"
            }
    
    def authenticate_google_drive(self) -> Dict[str, Any]:
        """Authenticate with Google Drive API"""
        try:
            oauth_manager = OAuthManager()
            self.gdrive_service = oauth_manager.authenticate()
            
            if oauth_manager.test_connection():
                return {
                    "success": True,
                    "message": "Successfully authenticated with Google Drive"
                }
            else:
                return {
                    "success": False,
                    "error": "Authentication test failed",
                    "message": "Google Drive authentication failed"
                }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "message": "Failed to authenticate with Google Drive"
            }
    
    def create_folder(self, folder_path: str) -> Dict[str, Any]:
        """Create a folder in Google Drive"""
        try:
            if not self.gdrive_service:
                return {
                    "success": False,
                    "error": "Google Drive service not authenticated",
                    "message": "Must authenticate with Google Drive first"
                }
            
            folder_id = self._create_folder_hierarchy(folder_path)
            if folder_id:
                self.created_folders.append(folder_path)
                return {
                    "success": True,
                    "folder_id": folder_id,
                    "folder_path": folder_path,
                    "message": f"Successfully created folder: {folder_path}"
                }
            else:
                return {
                    "success": False,
                    "error": "Failed to create folder",
                    "message": f"Could not create folder: {folder_path}"
                }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "message": f"Failed to create folder: {folder_path}"
            }
    
    def upload_file(self, file_path: str, target_folder: str, filename: str) -> Dict[str, Any]:
        """Upload a file to Google Drive"""
        try:
            if not self.gdrive_service:
                return {
                    "success": False,
                    "error": "Google Drive service not authenticated",
                    "message": "Must authenticate with Google Drive first"
                }
            
            # Get folder ID
            folder_id = self._get_folder_id(target_folder)
            if not folder_id:
                return {
                    "success": False,
                    "error": f"Target folder not found: {target_folder}",
                    "message": f"Cannot upload to non-existent folder: {target_folder}"
                }
            
            # Prepare file metadata
            file_metadata = {
                'name': filename,
                'parents': [folder_id]
            }
            
            # Upload file
            media = self.gdrive_service.files().create(
                body=file_metadata,
                media_body=file_path,
                fields='id'
            ).execute()
            
            result = {
                "filename": filename,
                "success": True,
                "file_id": media['id'],
                "folder_id": folder_id,
                "error_message": None
            }
            
            self.upload_results.append(result)
            
            return {
                "success": True,
                "file_id": media['id'],
                "folder_id": folder_id,
                "message": f"Successfully uploaded: {filename}"
            }
        except Exception as e:
            result = {
                "filename": filename,
                "success": False,
                "file_id": None,
                "folder_id": None,
                "error_message": str(e)
            }
            self.upload_results.append(result)
            
            return {
                "success": False,
                "error": str(e),
                "message": f"Failed to upload: {filename}"
            }
    
    def get_upload_summary(self) -> Dict[str, Any]:
        """Get summary of upload results"""
        successful_uploads = [r for r in self.upload_results if r.get("success", False)]
        failed_uploads = [r for r in self.upload_results if not r.get("success", False)]
        
        return {
            "success": True,
            "total_files": len(self.upload_results),
            "successful_uploads": len(successful_uploads),
            "failed_uploads": len(failed_uploads),
            "success_rate": len(successful_uploads) / len(self.upload_results) * 100 if self.upload_results else 0,
            "created_folders": self.created_folders,
            "upload_results": self.upload_results,
            "message": f"Upload summary: {len(successful_uploads)}/{len(self.upload_results)} successful"
        }
    
    def _analyze_file(self, file_path: str, filename: str) -> dict:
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
        elif file_ext == '.txt':
            file_type = "text"
        else:
            file_type = "unknown"
        
        # Extract date from filename if present
        date_match = re.search(r'(\d{4}[-_]\d{2}[-_]\d{2})', filename)
        creation_date = date_match.group(1) if date_match else datetime.now().strftime("%Y-%m-%d")
        
        return {
            "filename": filename,
            "file_path": file_path,
            "file_type": file_type,
            "creation_date": creation_date,
            "size": file_stat.st_size
        }
    
    def _create_folder_hierarchy(self, folder_path: str) -> str:
        """Create folder hierarchy in Google Drive"""
        folder_parts = folder_path.split('/')
        parent_id = 'root'
        
        for folder_name in folder_parts:
            if not folder_name:
                continue
                
            # Check if folder exists
            query = f"name='{folder_name}' and parents in '{parent_id}' and mimeType='application/vnd.google-apps.folder' and trashed=false"
            results = self.gdrive_service.files().list(q=query).execute()
            
            if results['files']:
                parent_id = results['files'][0]['id']
            else:
                # Create folder
                folder_metadata = {
                    'name': folder_name,
                    'mimeType': 'application/vnd.google-apps.folder',
                    'parents': [parent_id]
                }
                folder = self.gdrive_service.files().create(body=folder_metadata, fields='id').execute()
                parent_id = folder['id']
        
        return parent_id
    
    def _get_folder_id(self, folder_path: str) -> str:
        """Get folder ID for a given folder path"""
        if not folder_path:
            return None
            
        folder_parts = folder_path.split('/')
        parent_id = 'root'
        
        for folder_name in folder_parts:
            if not folder_name:
                continue
                
            query = f"name='{folder_name}' and parents in '{parent_id}' and mimeType='application/vnd.google-apps.folder' and trashed=false"
            results = self.gdrive_service.files().list(q=query).execute()
            
            if results['files']:
                parent_id = results['files'][0]['id']
            else:
                return None
        
        return parent_id

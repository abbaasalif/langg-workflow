"""
Token storage utilities for secure credential management
"""
import os
import json
from typing import Dict, Any, Optional
from datetime import datetime, timedelta


class TokenStorage:
    """Handles secure storage and retrieval of authentication tokens"""
    
    def __init__(self, storage_dir: str = "tokens"):
        self.storage_dir = storage_dir
        os.makedirs(storage_dir, exist_ok=True)
    
    def store_metadata(self, metadata: Dict[str, Any]) -> None:
        """Store authentication metadata"""
        metadata_file = os.path.join(self.storage_dir, "auth_metadata.json")
        
        # Add timestamp
        metadata["last_updated"] = datetime.now().isoformat()
        
        with open(metadata_file, 'w') as f:
            json.dump(metadata, f, indent=2)
    
    def get_metadata(self) -> Optional[Dict[str, Any]]:
        """Retrieve authentication metadata"""
        metadata_file = os.path.join(self.storage_dir, "auth_metadata.json")
        
        if not os.path.exists(metadata_file):
            return None
        
        try:
            with open(metadata_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error reading metadata: {e}")
            return None
    
    def is_token_valid(self, max_age_hours: int = 24) -> bool:
        """Check if stored token is still valid based on age"""
        metadata = self.get_metadata()
        if not metadata or "last_updated" not in metadata:
            return False
        
        try:
            last_updated = datetime.fromisoformat(metadata["last_updated"])
            max_age = timedelta(hours=max_age_hours)
            return datetime.now() - last_updated < max_age
        except Exception:
            return False
    
    def clear_storage(self) -> None:
        """Clear all stored authentication data"""
        for filename in os.listdir(self.storage_dir):
            if filename.endswith(('.pickle', '.json')):
                file_path = os.path.join(self.storage_dir, filename)
                try:
                    os.remove(file_path)
                except Exception as e:
                    print(f"Error removing {file_path}: {e}")
        
        print("Authentication storage cleared.")

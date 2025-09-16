"""
OAuth2 Manager for Google Drive API authentication
"""
import os
import json
import pickle
from typing import Optional, Dict, Any
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials
from cryptography.fernet import Fernet
import base64


class OAuthManager:
    """Manages OAuth2 authentication for Google Drive API"""
    
    # OAuth2 scopes for Google Drive
    SCOPES = [
        'https://www.googleapis.com/auth/drive.file',
        'https://www.googleapis.com/auth/drive.metadata.readonly'
    ]
    
    def __init__(self, credentials_path: str = "config/credentials.json", 
                 token_path: str = "tokens/token.pickle"):
        self.credentials_path = credentials_path
        self.token_path = token_path
        self.service = None
        
    def _get_encryption_key(self) -> bytes:
        """Generate or retrieve encryption key for token storage"""
        key_file = "tokens/encryption.key"
        if os.path.exists(key_file):
            with open(key_file, 'rb') as f:
                return f.read()
        else:
            key = Fernet.generate_key()
            os.makedirs(os.path.dirname(key_file), exist_ok=True)
            with open(key_file, 'wb') as f:
                f.write(key)
            return key
    
    def _encrypt_token(self, token_data: bytes) -> bytes:
        """Encrypt token data for secure storage"""
        key = self._get_encryption_key()
        fernet = Fernet(key)
        return fernet.encrypt(token_data)
    
    def _decrypt_token(self, encrypted_data: bytes) -> bytes:
        """Decrypt token data"""
        key = self._get_encryption_key()
        fernet = Fernet(key)
        return fernet.decrypt(encrypted_data)
    
    def _save_token(self, creds: Credentials) -> None:
        """Save encrypted credentials to file"""
        os.makedirs(os.path.dirname(self.token_path), exist_ok=True)
        
        # Serialize credentials
        token_data = pickle.dumps(creds)
        
        # Encrypt and save
        encrypted_data = self._encrypt_token(token_data)
        
        with open(self.token_path, 'wb') as token:
            token.write(encrypted_data)
    
    def _load_token(self) -> Optional[Credentials]:
        """Load and decrypt credentials from file"""
        if not os.path.exists(self.token_path):
            return None
            
        try:
            with open(self.token_path, 'rb') as token:
                encrypted_data = token.read()
            
            # Decrypt and deserialize
            token_data = self._decrypt_token(encrypted_data)
            creds = pickle.loads(token_data)
            
            return creds
        except Exception as e:
            print(f"Error loading token: {e}")
            return None
    
    def authenticate(self) -> Any:
        """Authenticate and return Google Drive service"""
        creds = self._load_token()
        
        # If there are no (valid) credentials available, let the user log in
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                print("Refreshing expired credentials...")
                creds.refresh(Request())
            else:
                print("Starting OAuth2 flow...")
                if not os.path.exists(self.credentials_path):
                    raise FileNotFoundError(
                        f"Credentials file not found at {self.credentials_path}. "
                        "Please download your OAuth2 credentials from Google Cloud Console."
                    )
                
                flow = InstalledAppFlow.from_client_secrets_file(
                    self.credentials_path, self.SCOPES)
                creds = flow.run_local_server(port=0)
            
            # Save the credentials for the next run
            self._save_token(creds)
        
        # Build the service
        self.service = build('drive', 'v3', credentials=creds)
        return self.service
    
    def get_service(self) -> Any:
        """Get authenticated Google Drive service"""
        if self.service is None:
            return self.authenticate()
        return self.service
    
    def revoke_credentials(self) -> None:
        """Revoke stored credentials"""
        creds = self._load_token()
        if creds:
            try:
                creds.revoke(Request())
            except Exception as e:
                print(f"Error revoking credentials: {e}")
        
        # Remove token file
        if os.path.exists(self.token_path):
            os.remove(self.token_path)
        
        self.service = None
        print("Credentials revoked and removed.")
    
    def test_connection(self) -> bool:
        """Test the Google Drive connection"""
        try:
            service = self.get_service()
            # Try to list files to test connection
            results = service.files().list(pageSize=1).execute()
            print("✅ Google Drive connection successful!")
            return True
        except Exception as e:
            print(f"❌ Google Drive connection failed: {e}")
            return False

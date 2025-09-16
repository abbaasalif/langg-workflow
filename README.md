# LangGraph Google Drive Upload Workflow

A sophisticated LangGraph workflow that automatically uploads reports to Google Drive based on rules defined in a process document. The workflow uses OAuth2 authentication and intelligently organizes files into appropriate folders.

## 🚀 Features

- **Intelligent File Organization**: Automatically categorizes files based on rules in a process document
- **OAuth2 Authentication**: Secure Google Drive authentication with automatic token refresh
- **LangGraph Workflow**: Robust workflow management with error handling and state tracking
- **Flexible Rules**: Define custom folder organization rules in a PDF process document
- **Progress Tracking**: Real-time status updates and comprehensive logging
- **Error Recovery**: Automatic retry mechanisms and detailed error reporting

## 📁 Project Structure

```
langgraph_gdrive_upload/
├── main.py                 # Main workflow entry point
├── requirements.txt        # Python dependencies
├── environment.yml         # Conda environment specification
├── workflow/
│   ├── __init__.py
│   ├── nodes.py           # LangGraph workflow nodes
│   ├── state.py           # State management
│   └── utils.py           # Helper functions
├── auth/
│   ├── __init__.py
│   ├── oauth_manager.py   # OAuth2 authentication
│   └── token_storage.py   # Token management
├── data/
│   ├── process_document.pdf  # Rules for file organization
│   └── reports/           # Mockup reports for testing
├── config/
│   ├── settings.json      # Configuration file
│   └── credentials.json   # Google OAuth2 credentials (you need to add this)
└── tokens/                # Encrypted token storage
```

## 🛠️ Setup Instructions

### 1. Create Conda Environment

```bash
# Create environment from YAML file
conda env create -f environment.yml

# Activate environment
conda activate langgraph-gdrive-upload
```

### 2. Google Drive API Setup

1. **Go to Google Cloud Console**
   - Visit [Google Cloud Console](https://console.cloud.google.com/)
   - Create a new project or select an existing one

2. **Enable Google Drive API**
   - Go to "APIs & Services" > "Library"
   - Search for "Google Drive API"
   - Click "Enable"

3. **Create OAuth2 Credentials**
   - Go to "APIs & Services" > "Credentials"
   - Click "Create Credentials" > "OAuth client ID"
   - Choose "Desktop application"
   - Download the JSON file

4. **Add Credentials**
   - Rename the downloaded file to `credentials.json`
   - Place it in the `config/` directory

### 3. Run the Workflow

```bash
# Activate environment
conda activate langgraph-gdrive-upload

# Run the workflow
python main.py
```

## 📋 Workflow Process

The workflow follows these steps:

1. **Document Parser**: Extracts folder organization rules from the process document PDF
2. **Report Analyzer**: Scans the reports directory and extracts file metadata
3. **Upload Planner**: Creates an upload plan based on the rules and file analysis
4. **Google Drive Authenticator**: Handles OAuth2 authentication
5. **Folder Manager**: Creates necessary folders in Google Drive
6. **File Uploader**: Uploads files to their designated folders
7. **Upload Validator**: Validates uploads and generates summary report

## 📄 Process Document Rules

The `data/process_document.pdf` file contains rules for organizing files. Example rules:

- **Reports with dates**: Go to `/Reports/YYYY/MM/` folder
- **Charts**: Go to `/Charts/` folder
- **PDF documents**: Go to `/Documents/` folder
- **Python files**: Go to `/Source/` folder
- **Default**: Any unmatched files go to `/Reports/` folder

## 🔧 Configuration

Edit `config/settings.json` to customize:

```json
{
  "process_document_path": "data/process_document.pdf",
  "reports_directory": "data/reports",
  "credentials_path": "config/credentials.json",
  "google_drive": {
    "root_folder": "LangGraph Reports",
    "backup_enabled": true,
    "overwrite_existing": false
  },
  "upload_settings": {
    "max_file_size_mb": 100,
    "allowed_extensions": [".pdf", ".png", ".jpg", ".jpeg", ".gif", ".py", ".ipynb", ".txt"],
    "retry_attempts": 3
  }
}
```

## 📊 Sample Reports

The workflow includes sample reports for testing:

- `sales_report_2024-09-16.txt` - Sales data report
- `quarterly_revenue_2024-09-15.txt` - Quarterly revenue report
- `monthly_summary_2024-09-16.pdf` - Monthly business summary
- `chart_generator_2024-09-16.py` - Python chart generation script

## 🔐 Security Features

- **Encrypted Token Storage**: Authentication tokens are encrypted before storage
- **OAuth2 Flow**: Secure user consent-based authentication
- **Automatic Token Refresh**: Handles token expiration automatically
- **Local Storage**: All sensitive data stored locally, not in cloud

## 🐛 Troubleshooting

### Common Issues

1. **"Credentials file not found"**
   - Ensure `config/credentials.json` exists
   - Follow the Google Drive API setup instructions

2. **"Authentication failed"**
   - Delete `tokens/token.pickle` and try again
   - Check that OAuth2 credentials are correct

3. **"No reports found"**
   - Ensure files exist in `data/reports/` directory
   - Check file extensions are supported

4. **"Permission denied"**
   - Ensure the Google account has Drive access
   - Check OAuth2 scopes in credentials

### Debug Mode

Enable detailed logging by modifying the configuration:

```json
{
  "debug_mode": true,
  "log_level": "DEBUG"
}
```

## 📝 Logs

The workflow generates detailed logs:

- `workflow_log.json` - Complete execution log
- Console output - Real-time status updates
- Error messages - Detailed error information

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For issues and questions:

1. Check the troubleshooting section
2. Review the logs for error details
3. Ensure all setup steps are completed
4. Create an issue with detailed error information

## 🔄 Workflow Diagram

```
[Document Parser] → [Report Analyzer] → [Upload Planner]
                                                      ↓
[Upload Validator] ← [File Uploader] ← [Folder Manager] ← [Google Drive Authenticator]
```

The workflow uses LangGraph's state management to pass data between nodes and handle errors gracefully.

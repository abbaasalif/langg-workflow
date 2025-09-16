# Setup Instructions for LangGraph Google Drive Upload Workflow

## Quick Start

### 1. Environment Setup

```bash
# Create conda environment
conda env create -f environment.yml

# Activate environment
conda activate langgraph-gdrive-upload
```

### 2. Google Drive API Setup

#### Step 1: Create Google Cloud Project
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Click "Select a project" → "New Project"
3. Enter project name: "LangGraph Drive Upload"
4. Click "Create"

#### Step 2: Enable Google Drive API
1. In the project dashboard, go to "APIs & Services" → "Library"
2. Search for "Google Drive API"
3. Click on "Google Drive API"
4. Click "Enable"

#### Step 3: Create OAuth2 Credentials
1. Go to "APIs & Services" → "Credentials"
2. Click "Create Credentials" → "OAuth client ID"
3. If prompted, configure OAuth consent screen:
   - Choose "External" user type
   - Fill in required fields (App name, User support email, Developer contact)
   - Add your email to test users
4. For Application type, choose "Desktop application"
5. Name it "LangGraph Drive Upload Client"
6. Click "Create"
7. Download the JSON file

#### Step 4: Add Credentials to Project
1. Rename the downloaded file to `credentials.json`
2. Move it to the `config/` directory in your project
3. The file should be at: `config/credentials.json`

### 3. Run the Workflow

```bash
# Make sure you're in the project directory
cd langgraph_gdrive_upload

# Activate the environment
conda activate langgraph-gdrive-upload

# Run the workflow
python main.py
```

## First Run Process

When you run the workflow for the first time:

1. **Authentication**: Your browser will open for Google OAuth2 consent
2. **Permissions**: Grant access to Google Drive
3. **Token Storage**: Authentication tokens will be encrypted and stored locally
4. **File Processing**: The workflow will process your reports and upload them

## File Organization

The workflow will create this folder structure in your Google Drive:

```
LangGraph Reports/
├── Reports/
│   ├── 2024/
│   │   ├── 09/
│   │   │   ├── sales_report_2024-09-16.txt
│   │   │   └── monthly_summary_2024-09-16.pdf
│   │   └── 10/
│   └── 2025/
├── Charts/
│   ├── quarterly_revenue_2024-09-15.png
│   └── device_analytics_2024-09-14.png
├── Documents/
│   └── technical_analysis_2024-09-15.pdf
└── Source/
    ├── chart_generator_2024-09-16.py
    └── quarterly_analysis_2024-09-15.ipynb
```

## Troubleshooting

### Issue: "Credentials file not found"
**Solution**: Ensure `config/credentials.json` exists and contains valid OAuth2 credentials.

### Issue: "Authentication failed"
**Solution**: 
1. Delete `tokens/token.pickle`
2. Run the workflow again
3. Complete the OAuth2 flow in your browser

### Issue: "No reports found"
**Solution**: 
1. Check that files exist in `data/reports/`
2. Verify file extensions are supported
3. Check the process document rules

### Issue: "Permission denied"
**Solution**:
1. Ensure your Google account has Drive access
2. Check OAuth2 scopes in credentials
3. Verify the app is authorized in your Google account

## Customization

### Modify Upload Rules
Edit `data/process_document.pdf` to change how files are organized.

### Change Configuration
Edit `config/settings.json` to modify:
- File paths
- Upload settings
- Google Drive options

### Add New File Types
Update the `allowed_extensions` list in `config/settings.json`.

## Security Notes

- Authentication tokens are encrypted before storage
- All sensitive data is stored locally
- OAuth2 provides secure, user-controlled access
- Tokens are automatically refreshed when needed

## Support

If you encounter issues:
1. Check the troubleshooting section above
2. Review the console output for error messages
3. Check `workflow_log.json` for detailed logs
4. Ensure all setup steps are completed correctly

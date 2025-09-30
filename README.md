# LLM Planner Agent Google Drive Upload Workflow

A sophisticated LangGraph workflow powered by an LLM Planner Agent that automatically uploads reports to Google Drive. The LLM agent analyzes process documents, plans the workflow, and executes actions using function calling capabilities.

## 🚀 Features

- **🧠 LLM Planner Agent**: Uses OpenAI GPT-4 with function calling to intelligently plan and execute the entire workflow
- **Function Calling Architecture**: LLM agent calls specific functions to read documents, scan files, authenticate, create folders, and upload files
- **Intelligent Planning**: Analyzes process documents and creates dynamic execution plans based on content
- **OAuth2 Authentication**: Secure Google Drive authentication with automatic token refresh
- **LangGraph Workflow**: Simplified workflow with a single planner agent node
- **Flexible Rules**: Define custom folder organization rules in a PDF process document
- **Progress Tracking**: Real-time status updates and comprehensive logging
- **Error Recovery**: LLM agent handles errors intelligently and adapts the plan
- **Smart Validation**: LLM-powered upload validation and performance analysis

## 📁 Project Structure

```
langgraph_gdrive_upload/
├── main.py                 # Main workflow entry point
├── requirements.txt        # Python dependencies
├── environment.yml         # Conda environment specification
├── workflow/
│   ├── __init__.py
│   ├── planner_agent.py   # LLM Planner Agent with function calling
│   ├── tools.py           # Function tools for the LLM to call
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

### 2. API Setup

#### OpenAI API Setup
1. **Get OpenAI API Key**
   - Visit [OpenAI Platform](https://platform.openai.com/)
   - Create an account or sign in
   - Go to "API Keys" section
   - Create a new API key

2. **Add API Key to Environment**
   - Copy `env.example` to `.env`
   - Add your OpenAI API key: `OPENAI_API_KEY=your_key_here`

#### Google Drive API Setup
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

The LLM Planner Agent workflow follows this intelligent process:

1. **🧠 LLM Planner Agent**: Receives the task to upload files to Google Drive
2. **📄 Function Call - read_process_document**: Reads and analyzes the process document to understand organization rules
3. **📁 Function Call - scan_reports_directory**: Scans the reports directory and gets file information
4. **🔐 Function Call - authenticate_google_drive**: Sets up Google Drive authentication
5. **📂 Function Call - create_folder**: Creates necessary folders in Google Drive based on the rules
6. **📤 Function Call - upload_file**: Uploads files to their designated folders (called for each file)
7. **📊 Function Call - get_upload_summary**: Gets final results and summary

The LLM agent intelligently decides the order of operations, handles errors, and adapts the plan based on the process document content and file analysis.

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
[🧠 LLM Planner Agent]
        ↓
[Function Calling Loop]
        ↓
┌─────────────────────────────────────────────────────────────┐
│  📄 read_process_document()                                 │
│  📁 scan_reports_directory()                                │
│  🔐 authenticate_google_drive()                             │
│  📂 create_folder() (called multiple times)                │
│  📤 upload_file() (called for each file)                   │
│  📊 get_upload_summary()                                    │
└─────────────────────────────────────────────────────────────┘
        ↓
[✅ Workflow Complete]
```

The LLM Planner Agent uses OpenAI GPT-4 with function calling to:
- **Intelligent Planning**: Analyzes the process document and creates a dynamic execution plan
- **Function Orchestration**: Calls the appropriate functions in the right order
- **Error Handling**: Adapts the plan when functions fail or return errors
- **Context Awareness**: Maintains conversation context to make informed decisions
- **Flexible Execution**: Can handle different document types and file structures

The workflow uses a single LangGraph node that contains the LLM agent, which then calls functions to execute the actual work.

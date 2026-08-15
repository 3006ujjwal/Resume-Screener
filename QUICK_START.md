# Quick Start Guide

## Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- Cohere API key (free at [cohere.com](https://cohere.com))

## Setup & Installation

### 1. Create Virtual Environment

```bash
cd "Resume Screener"
python -m venv venv
```

**Activate virtual environment:**
- **Windows:**
  ```bash
  venv\Scripts\activate
  ```
- **macOS/Linux:**
  ```bash
  source venv/bin/activate
  ```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment

```bash
# Copy the example env file
cp .env.example .env

# Edit .env and add your Cohere API key
# On Windows: notepad .env
# On macOS/Linux: nano .env
```

Set your API key:
```env
COHERE_API_KEY=your_actual_api_key_here
```

### 4. Create Data Directories

```bash
mkdir -p data/uploads data/results
```

## Running the Application

### Start Backend Server

```bash
python backend/app.py
```

You should see:
```
Starting Resume Screener at http://127.0.0.1:5000
```

### Open Frontend

Open your browser and navigate to:
```
http://localhost:5000
```

## How to Use

### 1. Upload Resumes (Upload Tab)
- Drag and drop resume files (PDF, DOCX, TXT)
- Or click to browse and select files
- Files are automatically parsed and stored in the database

### 2. Analyze Resumes (Analyze Tab)
- Enter the job description in the text area
- Select one or more candidates
- Click "Analyze Selected" or "Analyze All"
- The system will:
  - Extract skills from resumes
  - Match against job requirements
  - Generate AI insights using Cohere
  - Calculate match scores

### 3. View Results (Results Tab)
- See all analysis results ranked by score
- Search by candidate name
- Sort by score or date
- Click "View Details" to see:
  - Matched skills
  - Missing skills
  - AI-generated insights
  - Recommendations for improvement

## Troubleshooting

### "ModuleNotFoundError: No module named..."
- Make sure virtual environment is activated
- Run `pip install -r requirements.txt` again

### "COHERE_API_KEY not found"
- Check if `.env` file exists in the project root
- Verify your API key is set correctly
- Don't include quotes around the key value

### "Address already in use"
- The port 5000 is busy
- Either close the other application or change PORT in `.env`

### File upload fails
- Check file size (max 10MB)
- Supported formats: PDF, DOCX, DOC, TXT
- Ensure `data/uploads/` directory exists

## Project Structure

```
Resume Screener/
├── backend/              # Flask API backend
│   ├── app.py           # Main application
│   ├── models/          # Database models
│   ├── routes/          # API endpoints
│   ├── services/        # Business logic
│   └── utils/           # Helper functions
├── frontend/            # Web UI files
│   ├── index.html       # Main page
│   ├── style.css        # Styling
│   └── script.js        # Frontend logic
├── data/                # Data storage
│   ├── uploads/         # Uploaded resumes
│   └── results/         # Analysis results
└── requirements.txt     # Python dependencies
```

## API Endpoints

### Candidates
- `POST /api/upload` - Upload resume
- `GET /api/upload` - List all candidates
- `GET /api/upload/<id>` - Get candidate details
- `DELETE /api/upload/<id>` - Delete candidate

### Analysis
- `POST /api/analyze/candidate/<id>` - Analyze single candidate
- `POST /api/analyze/batch` - Analyze multiple candidates

### Results
- `GET /api/results` - List all results
- `GET /api/results/<id>` - Get specific result
- `GET /api/results/candidate/<id>` - Get candidate's results
- `POST /api/results/ranking` - Get ranked candidates
- `DELETE /api/results/<id>` - Delete result

## Features

✅ Resume parsing (PDF, DOCX, TXT)
✅ Skill extraction and matching
✅ AI-powered analysis with Cohere
✅ Candidate ranking and scoring
✅ Web-based user interface
✅ Database storage with SQLite
✅ Batch analysis
✅ Detailed candidate reports

## Next Steps

1. Get a free Cohere API key: https://cohere.com/
2. Add your API key to `.env`
3. Start uploading resumes!

## Support

For issues or questions:
1. Check the troubleshooting section above
2. Verify all dependencies are installed
3. Ensure the backend server is running
4. Check browser console for JavaScript errors

## License

MIT

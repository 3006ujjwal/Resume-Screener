# Resume Screening & Recommendation System

An intelligent resume screening and ranking application powered by Cohere AI. This system can parse resumes, extract skills, match them against job descriptions, and provide intelligent recommendations.

## Features

- 📄 **Resume Parsing**: Extract text from PDF and DOCX files
- 🎯 **Skill Matching**: Match candidate skills against job requirements
- 🏆 **Scoring & Ranking**: Intelligent scoring system for ranking candidates
- 🌐 **Web UI**: User-friendly interface for uploading and reviewing resumes
- 💾 **Database**: Persistent storage for resumes and scores
- 🤖 **AI-Powered**: Uses Cohere AI for intelligent text analysis and recommendations

## Project Structure

```
Resume Screener/
├── backend/                 # Flask API backend
│   ├── app.py              # Main Flask application
│   ├── config.py           # Configuration settings
│   ├── models/             # Database models
│   │   └── resume.py
│   ├── routes/             # API routes
│   │   ├── upload.py
│   │   ├── analysis.py
│   │   └── results.py
│   ├── services/           # Business logic
│   │   ├── resume_parser.py
│   │   ├── skill_matcher.py
│   │   └── ai_service.py   # Cohere AI integration
│   └── utils/              # Utility functions
│       └── file_handler.py
├── frontend/               # Web UI
│   ├── index.html
│   ├── style.css
│   ├── script.js
│   └── assets/
├── data/                   # Data storage
│   ├── uploads/           # Uploaded resumes
│   └── results/           # Analysis results
├── config/                # Configuration
│   └── database.py
├── requirements.txt       # Python dependencies
├── .env.example          # Environment variables template
├── .gitignore
└── README.md
```

## Prerequisites

- Python 3.8+
- pip (Python package manager)
- Cohere API key (get it from [cohere.com](https://cohere.com))

## Installation

1. **Clone or navigate to the project folder**
   ```bash
   cd "Resume Screener"
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/Scripts/activate  # On Windows
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env and add your Cohere API key
   ```

5. **Create required directories**
   ```bash
   mkdir -p data/uploads data/results
   ```

## Usage

1. **Start the backend server**
   ```bash
   python backend/app.py
   ```

2. **Open the web UI**
   - Open your browser and navigate to `http://localhost:5000`

3. **Upload and Screen Resumes**
   - Upload PDF/DOCX resumes
   - Enter job description
   - Get instant analysis and rankings

## API Endpoints

- `POST /api/upload` - Upload resume files
- `POST /api/analyze` - Analyze resumes against job description
- `GET /api/results` - Get analysis results
- `GET /api/candidates` - List all candidates
- `DELETE /api/candidates/<id>` - Delete candidate

## Configuration

Create a `.env` file with the following variables:

```env
COHERE_API_KEY=your_cohere_api_key_here
DATABASE_URL=sqlite:///data/resumes.db
FLASK_ENV=development
FLASK_DEBUG=True
UPLOAD_FOLDER=data/uploads
MAX_FILE_SIZE=10485760  # 10MB
```

## Technologies Used

- **Backend**: Flask, SQLAlchemy
- **Frontend**: HTML5, CSS3, Vanilla JavaScript
- **Database**: SQLite (easily replaceable with PostgreSQL/MySQL)
- **AI**: Cohere API
- **File Processing**: PyPDF2, python-docx

## Development

To add new features:

1. Create new routes in `backend/routes/`
2. Add business logic in `backend/services/`
3. Update database models in `backend/models/`
4. Create corresponding frontend components

## License

MIT

## Support

For issues and questions, please create an issue in the project repository.

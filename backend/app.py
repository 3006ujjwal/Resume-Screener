"""
Resume Screener - Main Flask Application
"""

import os
import sys
import sqlite3
from pathlib import Path

# Add the project root to sys.path
root_path = Path(__file__).parent.parent
if str(root_path) not in sys.path:
    sys.path.insert(0, str(root_path))

from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS
from dotenv import load_dotenv
from backend.extensions import db

# Load environment variables
# Check for .env first, fallback to .env.example since you are editing that file
BASE_DIR = Path(__file__).parent.parent
env_path = BASE_DIR / '.env'
if not env_path.exists():
    env_path = BASE_DIR / '.env.example'
load_dotenv(dotenv_path=env_path)

# Initialize Flask app
app = Flask(__name__, static_folder=str(BASE_DIR / 'frontend'), static_url_path='')

# Configuration
db_path = BASE_DIR / 'data' / 'resumes.db'
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key')
app.config['UPLOAD_FOLDER'] = str(BASE_DIR / 'data' / 'uploads')
app.config['MAX_CONTENT_LENGTH'] = 10 * 1024 * 1024 # 10MB

# Ensure folders exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(BASE_DIR / 'data' / 'results', exist_ok=True)

db.init_app(app)
CORS(app)

from backend.models.resume import Candidate, AnalysisResult
from backend.routes import upload_routes, analysis_routes, results_routes

app.register_blueprint(upload_routes.upload_bp)
app.register_blueprint(analysis_routes.analysis_bp)
app.register_blueprint(results_routes.results_bp)

def fix_database_schema():
    """Manually add missing columns to SQLite for the demo if they don't exist"""
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check if columns exist in candidates table
        cursor.execute("PRAGMA table_info(candidates)")
        columns = [column[1] for column in cursor.fetchall()]
        
        if 'preferred_roles' not in columns:
            print("Adding missing column 'preferred_roles' to candidates table...")
            cursor.execute("ALTER TABLE candidates ADD COLUMN preferred_roles TEXT")
            
        if 'summary' not in columns:
            print("Adding missing column 'summary' to candidates table...")
            cursor.execute("ALTER TABLE candidates ADD COLUMN summary TEXT")
            
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"Note: Database schema check/update skipped: {e}")

@app.route('/')
def index():
    return send_from_directory(app.static_folder, 'index.html')

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        fix_database_schema()
    
    host = os.getenv('HOST', '127.0.0.1')
    port = int(os.getenv('PORT', 5000))
    print(f"Starting Resume Screener at http://{host}:{port}")
    print(f"Loading environment from: {env_path}")
    app.run(host=host, port=port, debug=True)

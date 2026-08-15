"""
Database models for Resume Screener
"""

from datetime import datetime
import json
from backend.extensions import db

class Candidate(db.Model):
    """Model for storing candidate resume information"""
    
    __tablename__ = 'candidates'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    email = db.Column(db.String(255))
    phone = db.Column(db.String(20))
    file_name = db.Column(db.String(255), nullable=False)
    file_path = db.Column(db.String(500), nullable=False)
    resume_text = db.Column(db.Text)
    skills = db.Column(db.Text)  # JSON string
    experience_years = db.Column(db.Float, default=0)
    preferred_roles = db.Column(db.Text)  # JSON string
    summary = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    analysis_results = db.relationship('AnalysisResult', backref='candidate', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        """Convert model to dictionary safely"""
        def safe_json_load(data):
            if not data: return []
            try:
                parsed = json.loads(data)
                if isinstance(parsed, list):
                    return parsed
                return [str(parsed)]
            except:
                if data and isinstance(data, str):
                    return [s.strip() for s in data.split(',')]
                return []

        return {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'phone': self.phone,
            'file_name': self.file_name,
            'resume_text': self.resume_text if self.resume_text else "",
            'skills': safe_json_load(self.skills),
            'experience_years': self.experience_years or 0,
            'preferred_roles': safe_json_load(self.preferred_roles),
            'summary': self.summary or "Professional summary being generated...",
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }

class AnalysisResult(db.Model):
    """Model for storing analysis results"""
    
    __tablename__ = 'analysis_results'
    
    id = db.Column(db.Integer, primary_key=True)
    candidate_id = db.Column(db.Integer, db.ForeignKey('candidates.id'), nullable=False)
    job_description = db.Column(db.Text)
    overall_score = db.Column(db.Float, default=0)
    skills_match = db.Column(db.Float, default=0)
    experience_match = db.Column(db.Float, default=0)
    match_summary = db.Column(db.Text)
    matched_skills = db.Column(db.Text)
    missing_skills = db.Column(db.Text)
    recommendations = db.Column(db.Text)
    ai_insights = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        def safe_json_load(data):
            if not data: return []
            try:
                parsed = json.loads(data)
                return parsed if isinstance(parsed, list) else [parsed]
            except: return []

        return {
            'id': self.id,
            'candidate_id': self.candidate_id,
            'overall_score': self.overall_score,
            'matched_skills': safe_json_load(self.matched_skills),
            'missing_skills': safe_json_load(self.missing_skills),
            'recommendations': safe_json_load(self.recommendations),
            'ai_insights': self.ai_insights or "No insights available.",
            'created_at': self.created_at.isoformat()
        }

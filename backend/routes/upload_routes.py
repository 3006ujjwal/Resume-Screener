"""
Routes for resume upload functionality
"""

from flask import Blueprint, request, jsonify, current_app
from werkzeug.exceptions import RequestEntityTooLarge
import json
import os
from backend.extensions import db
from backend.models.resume import Candidate
from backend.utils.file_handler import (
    secure_save_file, extract_text_from_file, parse_candidate_info_from_text
)
from backend.services.ai_service import AIService

upload_bp = Blueprint('upload', __name__, url_prefix='/api/upload')

@upload_bp.route('', methods=['POST'])
def upload_resumes():
    """
    Upload one or multiple resume files (up to 20)
    
    Returns:
        JSON response with list of candidates
    """
    try:
        if 'file' not in request.files and 'files' not in request.files:
            return jsonify({'error': 'No files provided'}), 400
        
        files = request.files.getlist('files') or request.files.getlist('file')
        
        if len(files) > 20:
            return jsonify({'error': 'Maximum 20 files allowed at once'}), 400
        
        results = []
        ai_service = AIService()
        
        for file in files:
            if file.filename == '':
                continue
                
            # Save file
            filepath, filename = secure_save_file(file, current_app.config['UPLOAD_FOLDER'])
            
            # Extract text
            resume_text = extract_text_from_file(filepath)
            
            # AI Extraction of structured data (Skills, Experience, Roles)
            extracted_data = ai_service.extract_resume_data(resume_text)
            
            # Basic parsing for contact info as fallback
            candidate_info = parse_candidate_info_from_text(resume_text)
            
            # Create candidate record with AI-extracted data
            candidate = Candidate(
                name=candidate_info.get('name') or filename.split('.')[0],
                email=candidate_info.get('email'),
                phone=candidate_info.get('phone'),
                file_name=filename,
                file_path=filepath,
                resume_text=resume_text,
                skills=json.dumps(extracted_data.get('skills', [])),
                experience_years=extracted_data.get('experience_years', 0),
                preferred_roles=json.dumps(extracted_data.get('preferred_roles', [])),
                summary=extracted_data.get('summary', '')
            )
            
            db.session.add(candidate)
            db.session.flush() # Get ID
            
            results.append({
                'candidate': candidate.to_dict(),
                'analysis_preview': {
                    'skills': extracted_data.get('skills', []),
                    'experience': extracted_data.get('experience_years', 0),
                    'roles': extracted_data.get('preferred_roles', [])
                }
            })
            
        db.session.commit()
        
        return jsonify({
            'success': True,
            'count': len(results),
            'results': results,
            'message': f'{len(results)} resumes uploaded and analyzed by AI'
        }), 201
    
    except RequestEntityTooLarge:
        return jsonify({'error': 'File too large. Maximum size is 10MB per file'}), 413
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Error uploading files: {str(e)}'}), 500

@upload_bp.route('', methods=['GET'])
def list_candidates():
    try:
        candidates = Candidate.query.order_by(Candidate.created_at.desc()).all()
        return jsonify({
            'success': True,
            'candidates': [c.to_dict() for c in candidates],
            'total': len(candidates)
        }), 200
    except Exception as e:
        return jsonify({'error': f'Error retrieving candidates: {str(e)}'}), 500

@upload_bp.route('/<int:candidate_id>', methods=['GET'])
def get_candidate(candidate_id):
    """
    Get details of a specific candidate
    """
    try:
        candidate = Candidate.query.get(candidate_id)
        
        if not candidate:
            return jsonify({'error': 'Candidate not found'}), 404
        
        return jsonify({
            'success': True,
            'candidate': candidate.to_dict()
        }), 200
    except Exception as e:
        return jsonify({'error': f'Error retrieving candidate: {str(e)}'}), 500

@upload_bp.route('/<int:candidate_id>', methods=['DELETE'])
def delete_candidate(candidate_id):
    """
    Delete a candidate
    """
    try:
        candidate = Candidate.query.get(candidate_id)
        
        if not candidate:
            return jsonify({'error': 'Candidate not found'}), 404
            
        # Optional: Delete the physical file too
        if candidate.file_path and os.path.exists(candidate.file_path):
            try:
                os.remove(candidate.file_path)
            except:
                pass
                
        db.session.delete(candidate)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Candidate deleted successfully'
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Error deleting candidate: {str(e)}'}), 500

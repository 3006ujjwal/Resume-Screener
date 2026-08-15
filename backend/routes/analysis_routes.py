"""
Routes for resume analysis and job matching
"""

from flask import Blueprint, request, jsonify
import json
from backend.extensions import db
from backend.models.resume import Candidate, AnalysisResult
from backend.services.skill_matcher import SkillMatcher
from backend.services.ai_service import AIService
from backend.services.job_service import JobService
from backend.services.matching_engine import MatchingEngine

analysis_bp = Blueprint('analysis', __name__, url_prefix='/api/analyze')

@analysis_bp.route('/candidate/<int:candidate_id>/match-jobs', methods=['GET'])
def match_jobs(candidate_id):
    """
    Get relevant jobs and match score for a candidate
    Flow: Candidate Data -> Adzuna API -> Matching Engine -> Scores per role
    """
    try:
        candidate = Candidate.query.get(candidate_id)
        if not candidate:
            return jsonify({'error': 'Candidate not found'}), 404

        # 1. Prepare data for extraction/search
        ai_service = AIService()
        candidate_skills = json.loads(candidate.skills) if candidate.skills else []
        
        # If skills/roles weren't fully extracted during upload, do it now
        # (Usually handled in upload but good as fallback)
        resume_data = ai_service.extract_resume_data(candidate.resume_text)
        
        # 2. Get relevant jobs from Adzuna based on preferred roles/skills
        job_service = JobService()
        search_query = ", ".join(resume_data.get('preferred_roles', [])[:2]) or ", ".join(candidate_skills[:2])
        
        relevant_jobs = job_service.search_jobs(search_query)
        
        # 3. Use matching algorithm to score
        matching_engine = MatchingEngine()
        match_results = matching_engine.calculate_match(resume_data, relevant_jobs)
        
        return jsonify({
            'success': True,
            'candidate_id': candidate_id,
            'preferred_roles': resume_data.get('preferred_roles'),
            'summary': resume_data.get('summary'),
            'matches': match_results
        }), 200

    except Exception as e:
        return jsonify({'error': f'Error matching jobs: {str(e)}'}), 500

@analysis_bp.route('/candidate/<int:candidate_id>/details', methods=['POST'])
def get_detailed_analysis(candidate_id):
    """
    Generate analysis score in details, missing skills, and recommendations
    against a specific job description provided by the user.
    """
    try:
        data = request.get_json()
        job_description = data.get('job_description', '').strip()
        
        if not job_description:
            return jsonify({'error': 'Job description is required'}), 400
            
        candidate = Candidate.query.get(candidate_id)
        if not candidate:
            return jsonify({'error': 'Candidate not found'}), 404

        ai_service = AIService()
        analysis = ai_service.analyze_resume_against_job(candidate.resume_text, job_description)
        
        # Save analysis record
        analysis_result = AnalysisResult(
            candidate_id=candidate_id,
            job_description=job_description,
            overall_score=analysis.get('match_score', 0),
            matched_skills=json.dumps(analysis.get('matched_skills', [])),
            missing_skills=json.dumps(analysis.get('missing_skills', [])),
            recommendations=json.dumps(analysis.get('recommendations', [])),
            ai_insights=analysis.get('observations', '')
        )
        
        db.session.add(analysis_result)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'analysis': analysis_result.to_dict()
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Error in detailed analysis: {str(e)}'}), 500

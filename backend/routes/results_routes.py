"""
Routes for retrieving and managing analysis results
"""

from flask import Blueprint, request, jsonify
from backend.extensions import db
from backend.models.resume import Candidate, AnalysisResult

results_bp = Blueprint('results', __name__, url_prefix='/api/results')


@results_bp.route('/<int:analysis_id>', methods=['GET'])
def get_result(analysis_id):
    """
    Get a specific analysis result
    
    Args:
        analysis_id: The ID of the analysis result
        
    Returns:
        JSON response with analysis details
    """
    try:
        result = AnalysisResult.query.get(analysis_id)
        
        if not result:
            return jsonify({'error': 'Analysis result not found'}), 404
        
        candidate = Candidate.query.get(result.candidate_id)
        
        return jsonify({
            'success': True,
            'result': result.to_dict(),
            'candidate': candidate.to_dict() if candidate else None
        }), 200
    
    except Exception as e:
        return jsonify({'error': f'Error retrieving result: {str(e)}'}), 500


@results_bp.route('/candidate/<int:candidate_id>', methods=['GET'])
def get_candidate_results(candidate_id):
    """
    Get all analysis results for a candidate
    
    Args:
        candidate_id: The ID of the candidate
        
    Returns:
        JSON response with all analysis results for the candidate
    """
    try:
        candidate = Candidate.query.get(candidate_id)
        
        if not candidate:
            return jsonify({'error': 'Candidate not found'}), 404
        
        results = AnalysisResult.query.filter_by(candidate_id=candidate_id).all()
        
        return jsonify({
            'success': True,
            'candidate': candidate.to_dict(),
            'analyses': [r.to_dict() for r in results],
            'total': len(results)
        }), 200
    
    except Exception as e:
        return jsonify({'error': f'Error retrieving results: {str(e)}'}), 500


@results_bp.route('/ranking', methods=['POST'])
def get_ranking():
    """
    Get ranked list of candidates for a job description
    
    Request JSON:
        {
            'job_description': 'Job description text',
            'candidate_ids': [optional list of candidate IDs]
        }
        
    Returns:
        JSON response with ranked candidates
    """
    try:
        data = request.get_json()
        
        if not data or 'job_description' not in data:
            return jsonify({'error': 'Job description is required'}), 400
        
        candidate_ids = data.get('candidate_ids')
        
        # Get candidates
        if candidate_ids:
            candidates = Candidate.query.filter(Candidate.id.in_(candidate_ids)).all()
        else:
            candidates = Candidate.query.all()
        
        if not candidates:
            return jsonify({'error': 'No candidates found'}), 404
        
        # Get latest analysis for each candidate
        ranking = []
        
        for candidate in candidates:
            latest_analysis = AnalysisResult.query.filter_by(
                candidate_id=candidate.id
            ).order_by(AnalysisResult.created_at.desc()).first()
            
            if latest_analysis:
                ranking.append({
                    'candidate': candidate.to_dict(),
                    'score': latest_analysis.overall_score,
                    'analysis_id': latest_analysis.id
                })
        
        # Sort by score (descending)
        ranking.sort(key=lambda x: x['score'], reverse=True)
        
        return jsonify({
            'success': True,
            'ranking': ranking,
            'total': len(ranking)
        }), 200
    
    except Exception as e:
        return jsonify({'error': f'Error getting ranking: {str(e)}'}), 500


@results_bp.route('/<int:analysis_id>', methods=['DELETE'])
def delete_result(analysis_id):
    """
    Delete an analysis result
    
    Args:
        analysis_id: The ID of the analysis result
        
    Returns:
        JSON response confirming deletion
    """
    try:
        result = AnalysisResult.query.get(analysis_id)
        
        if not result:
            return jsonify({'error': 'Analysis result not found'}), 404
        
        db.session.delete(result)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Analysis result deleted successfully'
        }), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Error deleting result: {str(e)}'}), 500


@results_bp.route('', methods=['GET'])
def list_all_results():
    """
    Get all analysis results
    
    Returns:
        JSON response with all analysis results
    """
    try:
        results = AnalysisResult.query.order_by(AnalysisResult.created_at.desc()).all()
        
        return jsonify({
            'success': True,
            'results': [r.to_dict() for r in results],
            'total': len(results)
        }), 200
    
    except Exception as e:
        return jsonify({'error': f'Error retrieving results: {str(e)}'}), 500

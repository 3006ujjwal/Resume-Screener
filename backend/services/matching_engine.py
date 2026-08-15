"""
Matching engine for scoring candidates against jobs
"""

import json
from typing import List, Dict
from backend.services.skill_matcher import SkillMatcher

class MatchingEngine:
    """Service for calculating match scores between candidates and jobs"""
    
    @staticmethod
    def calculate_match(candidate_data: Dict, jobs: List[Dict]) -> List[Dict]:
        """
        Match a candidate against a list of jobs
        
        Args:
            candidate_data: Dict with 'skills', 'experience_years', 'preferred_roles'
            jobs: List of job objects from Adzuna
            
        Returns:
            List of jobs with match scores
        """
        results = []
        candidate_skills = candidate_data.get('skills', [])
        
        for job in jobs:
            # Extract skills from job description
            job_desc = job.get('description', '')
            job_title = job.get('title', '')
            job_skills = SkillMatcher.extract_skills_from_text(f"{job_title} {job_desc}")
            
            # Use SkillMatcher for base score
            match_result = SkillMatcher.match_skills(candidate_skills, job_skills)
            skill_score = match_result['match_percentage']
            
            # Role matching bonus
            role_bonus = 0
            preferred_roles = candidate_data.get('preferred_roles', [])
            for role in preferred_roles:
                if role.lower() in job_title.lower():
                    role_bonus = 15
                    break
            
            # Calculate final score (clamped at 100)
            final_score = min(100, skill_score + role_bonus)
            
            # Generate insights
            recommendations = SkillMatcher.get_skill_recommendations(
                candidate_skills, job_skills, match_result['missing_skills']
            )
            
            results.append({
                'job_id': job.get('id'),
                'job_title': job_title,
                'company': job.get('company'),
                'match_score': round(final_score, 2),
                'matched_skills': match_result['matched_skills'],
                'missing_skills': match_result['missing_skills'],
                'recommendations': recommendations,
                'url': job.get('url')
            })
            
        # Sort by match score descending
        results.sort(key=lambda x: x['match_score'], reverse=True)
        return results

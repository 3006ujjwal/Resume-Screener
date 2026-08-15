"""
Skill matching service for comparing resume skills with job requirements
"""

import json
import re
from typing import List, Dict, Tuple


class SkillMatcher:
    """Service for matching skills between resume and job description"""
    
    # Common skill synonyms and aliases
    SKILL_ALIASES = {
        'javascript': ['js', 'nodejs', 'node'],
        'python': ['py'],
        'java': [],
        'c++': ['cpp', 'c plus plus'],
        'c#': ['csharp', 'c sharp', 'dotnet', '.net'],
        'react': ['reactjs'],
        'angular': ['angularjs'],
        'vue': ['vuejs'],
        'nodejs': ['node', 'node.js'],
        'sql': ['mysql', 'postgresql', 'postgres', 'mssql', 'oracle'],
        'mongodb': ['mongo', 'nosql'],
        'docker': ['containerization'],
        'kubernetes': ['k8s', 'orchestration'],
        'aws': ['amazon web services'],
        'azure': ['microsoft azure'],
        'gcp': ['google cloud', 'google cloud platform'],
        'git': ['github', 'gitlab', 'bitbucket', 'version control'],
        'machine learning': ['ml', 'deep learning', 'neural networks'],
        'data science': ['data analytics', 'big data'],
        'agile': ['scrum', 'kanban'],
        'rest': ['restful', 'rest api'],
        'graphql': ['graphql api'],
        'microservices': ['microservice'],
        'html': ['html5'],
        'css': ['css3', 'sass', 'scss'],
    }
    
    @staticmethod
    def extract_skills_from_text(text: str) -> List[str]:
        """
        Extract skills from text using pattern matching
        
        Args:
            text: Text to extract skills from (resume or job description)
            
        Returns:
            List of extracted skills
        """
        # Common technical terms
        tech_skills = [
            'python', 'javascript', 'java', 'c\\+\\+', 'c#', 'ruby', 'php', 'swift', 'kotlin',
            'react', 'angular', 'vue', 'node(?:js)?', 'express', 'django', 'flask', 'spring',
            'sql', 'mongodb', 'postgres(?:ql)?', 'mysql', 'cassandra', 'redis', 'elasticsearch',
            'docker', 'kubernetes', 'jenkins', 'git(?:hub|lab)?', 'ci/cd', 'devops',
            'aws', 'azure', 'gcp', 'google cloud',
            'html5?', 'css3?', 'sass', 'bootstrap', 'tailwind',
            'machine learning', 'deep learning', 'tensorflow', 'pytorch', 'scikit-learn',
            'data science', 'analytics', 'tableau', 'power bi', 'spark',
            'rest(?:ful)?', 'graphql', 'grpc', 'microservices?',
            'agile', 'scrum', 'kanban', 'jira',
            'linux', 'unix', 'windows', 'macos',
            'git', 'svn', 'mercurial',
            'junit', 'pytest', 'jasmine', 'mocha',
            'api', 'json', 'xml', 'soap'
        ]
        
        skills = []
        text_lower = text.lower()
        
        for skill in tech_skills:
            # Create word boundary pattern
            pattern = r'\b' + skill + r'\b'
            if re.search(pattern, text_lower, re.IGNORECASE):
                # Normalize skill name
                normalized = skill.replace('\\', '')
                skills.append(normalized)
        
        return list(set(skills))  # Remove duplicates
    
    @staticmethod
    def normalize_skill(skill: str) -> str:
        """
        Normalize a skill name by checking aliases
        
        Args:
            skill: The skill to normalize
            
        Returns:
            Normalized skill name
        """
        skill_lower = skill.lower().strip()
        
        for canonical, aliases in SkillMatcher.SKILL_ALIASES.items():
            if skill_lower == canonical:
                return canonical
            if skill_lower in aliases:
                return canonical
        
        return skill_lower
    
    @staticmethod
    def match_skills(resume_skills: List[str], job_skills: List[str]) -> Dict:
        """
        Match skills between resume and job description
        
        Args:
            resume_skills: Skills from resume
            job_skills: Required skills from job description
            
        Returns:
            Dictionary with matched and missing skills
        """
        # Normalize skills
        normalized_resume = [SkillMatcher.normalize_skill(s) for s in resume_skills]
        normalized_job = [SkillMatcher.normalize_skill(s) for s in job_skills]
        
        # Remove duplicates while preserving order
        normalized_resume = list(dict.fromkeys(normalized_resume))
        normalized_job = list(dict.fromkeys(normalized_job))
        
        # Find matches
        matched_skills = []
        missing_skills = []
        
        for job_skill in normalized_job:
            if job_skill in normalized_resume:
                matched_skills.append(job_skill)
            else:
                missing_skills.append(job_skill)
        
        # Calculate match percentage
        match_percentage = (len(matched_skills) / len(normalized_job) * 100) if normalized_job else 0
        
        return {
            'matched_skills': matched_skills,
            'missing_skills': missing_skills,
            'match_percentage': round(match_percentage, 2),
            'total_required': len(normalized_job),
            'total_matched': len(matched_skills)
        }
    
    @staticmethod
    def calculate_skill_score(resume_skills: List[str], job_skills: List[str]) -> float:
        """
        Calculate a skill match score (0-100)
        
        Args:
            resume_skills: Skills from resume
            job_skills: Required skills from job description
            
        Returns:
            Score between 0 and 100
        """
        if not job_skills:
            return 100.0
        
        match_result = SkillMatcher.match_skills(resume_skills, job_skills)
        return match_result['match_percentage']
    
    @staticmethod
    def get_skill_recommendations(
        resume_skills: List[str],
        job_skills: List[str],
        missing_skills: List[str]
    ) -> List[str]:
        """
        Generate recommendations based on missing skills
        
        Args:
            resume_skills: Skills from resume
            job_skills: Required skills
            missing_skills: Missing skills
            
        Returns:
            List of recommendations
        """
        recommendations = []
        
        if missing_skills:
            top_missing = missing_skills[:3]
            for skill in top_missing:
                recommendations.append(f"Consider gaining experience with {skill}")
        
        # Suggest complementary skills
        if 'python' in missing_skills and 'data science' in job_skills:
            recommendations.append("Python is essential for data science roles - consider learning it")
        
        if 'docker' in missing_skills and 'devops' in job_skills:
            recommendations.append("Docker/Kubernetes skills are important for DevOps roles")
        
        return recommendations

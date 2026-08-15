"""
Cohere AI service for intelligent resume analysis
"""

import os
import json
import cohere
from typing import Dict, List, Tuple

class AIService:
    """Service for AI-powered resume analysis using Cohere"""
    
    def __init__(self):
        """Initialize Cohere client"""
        api_key = os.getenv('COHERE_API_KEY')
        if not api_key:
            print("Warning: COHERE_API_KEY environment variable not set")
            self.client = None
        else:
            self.client = cohere.ClientV2(api_key=api_key)
        
        # Use the specific model provided in .env
        self.model = os.getenv('COHERE_MODEL', 'command-a-03-2025')
    
    def extract_resume_data(self, resume_text: str) -> Dict:
        """
        Extract structured data: Skills, Experience, Preferred Roles, and Summary
        """
        if not self.client:
            return {
                "skills": ["Python", "Data Analysis"],
                "experience_years": 3,
                "preferred_roles": ["Data Analyst", "Python Developer"],
                "summary": "AI extraction requires a valid Cohere API Key."
            }

        try:
            prompt = f"""Extract the following information from this resume in strictly valid JSON format:
            1. skills: A list of technical and soft skills.
            2. experience_years: Total years of professional experience (as a number).
            3. preferred_roles: Top 3 job titles this candidate is best suited for.
            4. summary: A 2-sentence professional summary.

            Resume Text:
            {resume_text[:4000]}
            
            Return ONLY the JSON object."""
            
            response = self.client.chat(
                model=self.model,
                messages=[{"role": "user", "content": prompt}]
            )
            
            content = response.message.content[0].text.strip()
            # Remove markdown code blocks if present
            if content.startswith("```"):
                content = content.split("```")[1]
                if content.startswith("json"):
                    content = content[4:]
            
            return json.loads(content.strip())
        except Exception as e:
            print(f"Extraction Error: {str(e)}")
            return {"skills": [], "experience_years": 0, "preferred_roles": [], "summary": "Error extracting summary."}

    def analyze_resume_against_job(self, resume_text: str, job_description: str) -> Dict:
        """Analyze resume against a specific job description"""
        if not self.client:
            return {'match_score': 0, 'matched_skills': [], 'missing_skills': [], 'recommendations': []}

        try:
            prompt = f"""Analyze this resume against the job description. Return JSON with:
            - match_score (0-100)
            - matched_skills (list)
            - missing_skills (list)
            - recommendations (list of 3 items)
            
            Resume: {resume_text[:2000]}
            Job: {job_description[:2000]}"""
            
            response = self.client.chat(
                model=self.model,
                messages=[{"role": "user", "content": prompt}]
            )
            
            content = response.message.content[0].text.strip()
            if "```" in content:
                content = content.split("```")[1].replace("json", "")
                
            return json.loads(content.strip())
        except Exception as e:
            return {'match_score': 0, 'matched_skills': [], 'missing_skills': [], 'recommendations': []}

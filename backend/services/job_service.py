"""
Job service for fetching relevant jobs from Adzuna API
"""

import os
import requests
from typing import List, Dict
from dotenv import load_dotenv
from pathlib import Path

class JobService:
    """Service for interacting with Adzuna API"""
    
    def __init__(self):
        # Force reload keys from .env.example since that is where you set them
        base_dir = Path(__file__).parent.parent.parent
        env_path = base_dir / '.env.example'
        
        # override=True ensures it picks up your latest changes from the file
        load_dotenv(dotenv_path=env_path, override=True)
        
        self.app_id = os.getenv('ADZUNA_APP_ID')
        self.app_key = os.getenv('ADZUNA_APP_KEY')
        self.base_url = "https://api.adzuna.com/v1/api/jobs"
        
        # Check if keys are actually loaded
        if not self.app_id or "your_" in self.app_id:
            print(f"CRITICAL: Adzuna App ID not found or default in {env_path}")
        else:
            print(f"SUCCESS: Adzuna Service initialized with ID: {self.app_id}")

    def search_jobs(self, query: str, results_per_page: int = 5) -> List[Dict]:
        """
        Search for jobs with automatic country fallback
        """
        # Take the most relevant part of the query
        clean_query = query.split(',')[0].strip()
        
        # If no keys, return a very obvious 'API KEYS MISSING' mock
        if not self.app_id or "your_" in self.app_id or not self.app_key:
            return self._mock_jobs(clean_query, "API KEYS MISSING IN .ENV.EXAMPLE")

        # Try India first, then UK
        for country in ['in', 'gb']:
            print(f"Adzuna: Searching for '{clean_query}' in '{country}'...")
            jobs = self._call_api(clean_query, country, results_per_page)
            if jobs:
                print(f"Adzuna: Found {len(jobs)} real jobs!")
                return jobs
        
        print(f"Adzuna: Zero results found for '{clean_query}'. Showing fallback.")
        return self._mock_jobs(clean_query, "No results found on Adzuna for this role")

    def _call_api(self, query: str, country: str, count: int) -> List[Dict]:
        endpoint = f"{self.base_url}/{country}/search/1"
        params = {
            'app_id': self.app_id,
            'app_key': self.app_key,
            'results_per_page': count,
            'what': query,
            'content-type': 'application/json'
        }
        try:
            response = requests.get(endpoint, params=params, timeout=10)
            if response.status_code == 200:
                data = response.json()
                results = data.get('results', [])
                return [{
                    'id': str(item.get('id')),
                    'title': item.get('title', '').replace('<strong>', '').replace('</strong>', ''),
                    'company': item.get('company', {}).get('display_name', 'Company'),
                    'location': item.get('location', {}).get('display_name', 'Remote'),
                    'description': item.get('description', '').replace('<strong>', '').replace('</strong>', ''),
                    'url': item.get('redirect_url'),
                    'match_score': 0 
                } for item in results]
            else:
                print(f"Adzuna API Error {response.status_code}: {response.text}")
        except Exception as e:
            print(f"Adzuna Connection Error: {e}")
        return []

    def _mock_jobs(self, query: str, reason: str) -> List[Dict]:
        """Very obvious mock data to help debugging"""
        return [{
            'id': 'debug-mock',
            'title': f'{query} (Live Search Failed)',
            'company': 'System Debugger',
            'location': 'Check Terminal',
            'description': f'Reason: {reason}. Please check your backend terminal for error messages.',
            'url': 'https://www.adzuna.in'
        }]

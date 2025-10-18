"""Tests for the README Agent."""

import pytest
from agent import READMEAgent
from models import DiffAnalysis, READMEUpdate


class TestREADMEAgent:
    """Test cases for READMEAgent."""
    
    def test_agent_initialization(self):
        """Test agent initialization."""
        agent = READMEAgent()
        assert agent is not None
        assert agent.llm is not None
    
    def test_diff_analysis(self):
        """Test diff analysis functionality."""
        agent = READMEAgent()
        
        # Mock diff data
        diff_data = [
            {
                "filename": "main.py",
                "status": "modified",
                "patch": "+def new_function():\n+    return 'hello'",
                "additions": 2,
                "deletions": 0
            }
        ]
        
        # Test processing
        response = agent.process_diff(diff_data, "")
        
        assert response is not None
        assert len(response.analysis) > 0
        assert response.confidence_score >= 0.0
        assert response.confidence_score <= 1.0
    
    def test_readme_update_generation(self):
        """Test README update generation."""
        agent = READMEAgent()
        
        # Mock diff data with API changes
        diff_data = [
            {
                "filename": "api.py",
                "status": "modified",
                "patch": "+def new_api_endpoint():\n+    return {'status': 'ok'}",
                "additions": 2,
                "deletions": 0
            }
        ]
        
        current_readme = "# My Project\n\n## Installation\n\npip install myproject"
        
        response = agent.process_diff(diff_data, current_readme)
        
        assert response is not None
        assert len(response.readme_updates) >= 0
        assert response.confidence_score >= 0.0

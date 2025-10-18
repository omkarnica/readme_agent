"""Pydantic models for the README Agent."""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel


class GitHubWebhookPayload(BaseModel):
    """GitHub webhook payload model."""
    action: str
    pull_request: Optional[Dict[str, Any]] = None
    repository: Dict[str, Any]
    commits: Optional[List[Dict[str, Any]]] = None


class DiffAnalysis(BaseModel):
    """Model for diff analysis results."""
    file_path: str
    change_type: str  # 'added', 'modified', 'deleted'
    lines_added: int
    lines_removed: int
    content_summary: str
    documentation_impact: str
    suggested_readme_sections: List[str]


class READMEUpdate(BaseModel):
    """Model for README update suggestions."""
    section: str
    current_content: Optional[str]
    suggested_content: str
    reasoning: str
    priority: str  # 'high', 'medium', 'low'


class AgentResponse(BaseModel):
    """Response from the LangGraph agent."""
    analysis: List[DiffAnalysis]
    readme_updates: List[READMEUpdate]
    confidence_score: float
    recommendations: List[str]


class GitHubCommitRequest(BaseModel):
    """Request model for manual GitHub commit processing."""
    owner: str
    repo: str
    commit_sha: str
    branch: Optional[str] = None


class ProcessRepositoryRequest(BaseModel):
    """Request model for processing entire repository."""
    owner: str
    repo: str
    branch: str = "main"
    include_commits: int = 10

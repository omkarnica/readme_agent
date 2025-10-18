"""GitHub API client for fetching repository data and diffs."""

import base64
from typing import List, Dict, Any, Optional
from github import Github
from github.GithubException import GithubException
from config import settings


class GitHubClient:
    """GitHub API client wrapper."""
    
    def __init__(self):
        """Initialize GitHub client with token."""
        self.github = Github(settings.github_token)
    
    def get_repository(self, owner: str, repo: str):
        """Get repository object."""
        try:
            return self.github.get_repo(f"{owner}/{repo}")
        except GithubException as e:
            raise Exception(f"Failed to get repository {owner}/{repo}: {e}")
    
    def get_commit_diff(self, owner: str, repo: str, commit_sha: str) -> str:
        """Get diff for a specific commit."""
        try:
            repo_obj = self.get_repository(owner, repo)
            commit = repo_obj.get_commit(commit_sha)
            return commit.files
        except GithubException as e:
            raise Exception(f"Failed to get commit diff: {e}")
    
    def get_pull_request_diff(self, owner: str, repo: str, pr_number: int) -> List[Dict[str, Any]]:
        """Get diff for a pull request."""
        try:
            repo_obj = self.get_repository(owner, repo)
            pr = repo_obj.get_pull(pr_number)
            return list(pr.get_files())
        except GithubException as e:
            raise Exception(f"Failed to get PR diff: {e}")
    
    def get_readme_content(self, owner: str, repo: str, branch: str = "main") -> Optional[str]:
        """Get current README content."""
        try:
            repo_obj = self.get_repository(owner, repo)
            try:
                readme = repo_obj.get_readme()
                return base64.b64decode(readme.content).decode('utf-8')
            except GithubException:
                # README doesn't exist
                return None
        except Exception as e:
            raise Exception(f"Failed to get README content: {e}")
    
    def update_readme(self, owner: str, repo: str, content: str, 
                     commit_message: str, branch: str = "main") -> bool:
        """Update README file in repository."""
        try:
            repo_obj = self.get_repository(owner, repo)
            
            # Check if README exists
            try:
                readme = repo_obj.get_readme()
                # Update existing README
                repo_obj.update_file(
                    path=readme.path,
                    message=commit_message,
                    content=content,
                    sha=readme.sha,
                    branch=branch
                )
            except GithubException:
                # Create new README
                repo_obj.create_file(
                    path="README.md",
                    message=commit_message,
                    content=content,
                    branch=branch
                )
            
            return True
        except Exception as e:
            raise Exception(f"Failed to update README: {e}")
    
    def get_recent_commits(self, owner: str, repo: str, branch: str = "main", 
                          limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent commits from repository."""
        try:
            repo_obj = self.get_repository(owner, repo)
            commits = repo_obj.get_commits(sha=branch)[:limit]
            
            return [
                {
                    "sha": commit.sha,
                    "message": commit.commit.message,
                    "author": commit.commit.author.name,
                    "date": commit.commit.author.date.isoformat(),
                    "url": commit.html_url
                }
                for commit in commits
            ]
        except Exception as e:
            raise Exception(f"Failed to get recent commits: {e}")
    
    def create_pull_request(self, owner: str, repo: str, title: str, 
                           body: str, head: str, base: str = "main") -> str:
        """Create a pull request for README updates."""
        try:
            repo_obj = self.get_repository(owner, repo)
            pr = repo_obj.create_pull(
                title=title,
                body=body,
                head=head,
                base=base
            )
            return pr.html_url
        except Exception as e:
            raise Exception(f"Failed to create pull request: {e}")

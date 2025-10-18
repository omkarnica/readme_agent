"""FastAPI application for the README Agent."""

import hmac
import hashlib
import json
from typing import Dict, Any
from fastapi import FastAPI, HTTPException, Request, Depends, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

# Load environment variables first
load_dotenv()

from github_client import GitHubClient
from agent import READMEAgent
from models import (
    GitHubWebhookPayload, 
    GitHubCommitRequest, 
    ProcessRepositoryRequest,
    AgentResponse
)
from config import settings

# Initialize FastAPI app
app = FastAPI(
    title="README Agent",
    description="AI Agent that analyzes code changes and automatically updates README.md files",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize clients
github_client = GitHubClient()
readme_agent = READMEAgent()


def verify_github_webhook(payload: bytes, signature: str) -> bool:
    """Verify GitHub webhook signature."""
    if not settings.github_webhook_secret:
        return True  # Skip verification if no secret is set
    
    expected_signature = hmac.new(
        settings.github_webhook_secret.encode(),
        payload,
        hashlib.sha256
    ).hexdigest()
    
    return hmac.compare_digest(f"sha256={expected_signature}", signature)


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "README Agent API",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


@app.post("/webhook/github")
async def github_webhook(
    request: Request,
    background_tasks: BackgroundTasks
):
    """Handle GitHub webhook events."""
    try:
        # Get raw body and signature
        body = await request.body()
        signature = request.headers.get("X-Hub-Signature-256", "")
        
        # Verify webhook signature
        if not verify_github_webhook(body, signature):
            raise HTTPException(status_code=401, detail="Invalid webhook signature")
        
        # Parse payload
        payload_data = json.loads(body.decode())
        payload = GitHubWebhookPayload(**payload_data)
        
        # Process in background
        background_tasks.add_task(process_webhook_event, payload)
        
        return {"message": "Webhook received and processing"}
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error processing webhook: {str(e)}")


async def process_webhook_event(payload: GitHubWebhookPayload):
    """Process GitHub webhook event in background."""
    try:
        repo_info = payload.repository
        owner = repo_info["owner"]["login"]
        repo_name = repo_info["name"]
        
        if payload.action == "opened" and payload.pull_request:
            # Process pull request
            pr_number = payload.pull_request["number"]
            await process_pull_request(owner, repo_name, pr_number)
            
        elif payload.action == "push" and payload.commits:
            # Process commits
            for commit in payload.commits:
                commit_sha = commit["id"]
                await process_commit(owner, repo_name, commit_sha)
                
    except Exception as e:
        print(f"Error processing webhook event: {e}")


async def process_pull_request(owner: str, repo_name: str, pr_number: int):
    """Process a pull request for README updates."""
    try:
        # Get PR diff
        diff_files = github_client.get_pull_request_diff(owner, repo_name, pr_number)
        
        # Convert to our format
        diff_data = []
        for file in diff_files:
            diff_data.append({
                "filename": file.filename,
                "status": file.status,
                "patch": file.patch,
                "additions": file.additions,
                "deletions": file.deletions
            })
        
        # Get current README
        current_readme = github_client.get_readme_content(owner, repo_name) or ""
        
        # Analyze with agent
        response = readme_agent.process_diff(diff_data, current_readme)
        
        # Generate updated README
        updated_readme = generate_updated_readme(current_readme, response.readme_updates)
        
        if updated_readme != current_readme:
            # Create a new branch and commit
            branch_name = f"readme-update-pr-{pr_number}"
            commit_message = f"Auto-update README for PR #{pr_number}"
            
            # Note: In a real implementation, you'd create a branch and commit
            # For now, we'll just log the changes
            print(f"README updates generated for PR #{pr_number}")
            print(f"Updated content preview: {updated_readme[:200]}...")
        
    except Exception as e:
        print(f"Error processing PR {pr_number}: {e}")


async def process_commit(owner: str, repo_name: str, commit_sha: str):
    """Process a commit for README updates."""
    try:
        # Get commit diff
        diff_files = github_client.get_commit_diff(owner, repo_name, commit_sha)
        
        # Convert to our format
        diff_data = []
        for file in diff_files:
            diff_data.append({
                "filename": file.filename,
                "status": file.status,
                "patch": file.patch,
                "additions": file.additions,
                "deletions": file.deletions
            })
        
        # Get current README
        current_readme = github_client.get_readme_content(owner, repo_name) or ""
        
        # Analyze with agent
        response = readme_agent.process_diff(diff_data, current_readme)
        
        # Generate updated README
        updated_readme = generate_updated_readme(current_readme, response.readme_updates)
        
        if updated_readme != current_readme:
            # Update README directly
            commit_message = f"Auto-update README for commit {commit_sha[:7]}"
            github_client.update_readme(owner, repo_name, updated_readme, commit_message)
            print(f"README updated for commit {commit_sha}")
        
    except Exception as e:
        print(f"Error processing commit {commit_sha}: {e}")


@app.post("/analyze/commit", response_model=AgentResponse)
async def analyze_commit(request: GitHubCommitRequest):
    """Analyze a specific commit for README updates."""
    try:
        # Get commit diff
        diff_files = github_client.get_commit_diff(request.owner, request.repo, request.commit_sha)
        
        # Convert to our format
        diff_data = []
        for file in diff_files:
            diff_data.append({
                "filename": file.filename,
                "status": file.status,
                "patch": file.patch,
                "additions": file.additions,
                "deletions": file.deletions
            })
        
        # Get current README
        current_readme = github_client.get_readme_content(request.owner, request.repo) or ""
        
        # Analyze with agent
        response = readme_agent.process_diff(diff_data, current_readme)
        
        return response
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error analyzing commit: {str(e)}")


@app.post("/analyze/repository", response_model=AgentResponse)
async def analyze_repository(request: ProcessRepositoryRequest):
    """Analyze recent commits in a repository for README updates."""
    try:
        # Get recent commits
        commits = github_client.get_recent_commits(
            request.owner, 
            request.repo, 
            request.branch, 
            request.include_commits
        )
        
        # Process each commit
        all_diff_data = []
        for commit in commits:
            try:
                diff_files = github_client.get_commit_diff(request.owner, request.repo, commit["sha"])
                for file in diff_files:
                    all_diff_data.append({
                        "filename": file.filename,
                        "status": file.status,
                        "patch": file.patch,
                        "additions": file.additions,
                        "deletions": file.deletions,
                        "commit_sha": commit["sha"]
                    })
            except Exception as e:
                print(f"Error processing commit {commit['sha']}: {e}")
                continue
        
        # Get current README
        current_readme = github_client.get_readme_content(request.owner, request.repo) or ""
        
        # Analyze with agent
        response = readme_agent.process_diff(all_diff_data, current_readme)
        
        return response
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error analyzing repository: {str(e)}")


@app.post("/update-readme")
async def update_readme(
    owner: str,
    repo: str,
    updates: list,
    commit_message: str = "Auto-update README",
    branch: str = "main"
):
    """Update README with generated changes."""
    try:
        # Get current README
        current_readme = github_client.get_readme_content(owner, repo) or ""
        
        # Generate updated README
        updated_readme = generate_updated_readme(current_readme, updates)
        
        # Update README
        success = github_client.update_readme(owner, repo, updated_readme, commit_message, branch)
        
        if success:
            return {"message": "README updated successfully", "updated": True}
        else:
            return {"message": "Failed to update README", "updated": False}
            
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error updating README: {str(e)}")


def generate_updated_readme(current_readme: str, updates: list) -> str:
    """Generate updated README content based on suggested updates."""
    if not updates:
        return current_readme
    
    # Simple implementation - in production, use more sophisticated merging
    updated_readme = current_readme
    
    for update in updates:
        section = update.section
        suggested_content = update.suggested_content
        
        # Find and replace section (simplified)
        if f"## {section}" in updated_readme:
            # Replace existing section
            start_marker = f"## {section}"
            lines = updated_readme.split('\n')
            new_lines = []
            in_section = False
            
            for line in lines:
                if line.startswith(start_marker):
                    in_section = True
                    new_lines.append(line)
                    new_lines.append("")
                    new_lines.append(suggested_content)
                    new_lines.append("")
                elif in_section and line.startswith("## "):
                    in_section = False
                    new_lines.append(line)
                elif not in_section:
                    new_lines.append(line)
            
            updated_readme = '\n'.join(new_lines)
        else:
            # Add new section
            updated_readme += f"\n\n## {section}\n\n{suggested_content}\n"
    
    return updated_readme


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug
    )

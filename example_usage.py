#!/usr/bin/env python3
"""Example usage of the README Agent."""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables first
load_dotenv()

# Add the project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from agent import READMEAgent
from models import AgentResponse

def example_analyze_diff():
    """Example of analyzing a code diff."""
    print("🔍 Example: Analyzing Code Diff")
    print("-" * 40)
    
    # Initialize agent
    agent = READMEAgent()
    
    # Example diff data (simulating a GitHub diff)
    diff_data = [
        {
            "filename": "api.py",
            "status": "modified",
            "patch": """
+def new_api_endpoint():
+    \"\"\"New API endpoint for user authentication.\"\"\"
+    return {"status": "success", "message": "User authenticated"}
+
+def get_user_profile(user_id: int):
+    \"\"\"Get user profile by ID.\"\"\"
+    return {"user_id": user_id, "name": "John Doe"}
""",
            "additions": 8,
            "deletions": 0
        },
        {
            "filename": "requirements.txt",
            "status": "modified",
            "patch": """
+fastapi==0.104.1
+uvicorn==0.24.0
""",
            "additions": 2,
            "deletions": 0
        }
    ]
    
    # Current README content
    current_readme = """# My API Project

## Installation

```bash
pip install -r requirements.txt
```

## Usage

Basic usage example.

## API Reference

Coming soon...
"""
    
    print("📝 Current README:")
    print(current_readme)
    print("\n" + "="*50 + "\n")
    
    # Analyze the diff
    print("🤖 Analyzing diff with AI agent...")
    response = agent.process_diff(diff_data, current_readme)
    
    print(f"📊 Analysis Results:")
    print(f"   Confidence Score: {response.confidence_score:.2f}")
    print(f"   Files Analyzed: {len(response.analysis)}")
    print(f"   README Updates: {len(response.readme_updates)}")
    
    print(f"\n🔍 File Analysis:")
    for analysis in response.analysis:
        print(f"   📄 {analysis.file_path}")
        print(f"      Type: {analysis.change_type}")
        print(f"      Impact: {analysis.documentation_impact}")
        print(f"      Summary: {analysis.content_summary}")
        print()
    
    print(f"📝 README Update Suggestions:")
    for update in response.readme_updates:
        print(f"   📋 Section: {update.section}")
        print(f"      Priority: {update.priority}")
        print(f"      Reasoning: {update.reasoning}")
        print(f"      Suggested Content: {update.suggested_content[:100]}...")
        print()
    
    print(f"💡 Recommendations:")
    for rec in response.recommendations:
        print(f"   • {rec}")
    
    return response

def example_github_integration():
    """Example of GitHub integration (requires valid tokens)."""
    print("\n🔗 Example: GitHub Integration")
    print("-" * 40)
    
    # Check if environment variables are set
    if not os.getenv("GITHUB_TOKEN") or not os.getenv("GROQ_API_KEY"):
        print("⚠️  GitHub integration requires GITHUB_TOKEN and GROQ_API_KEY environment variables")
        print("   Set them in your .env file to test GitHub integration")
        return
    
    try:
        from github_client import GitHubClient
        
        # Initialize GitHub client
        github = GitHubClient()
        
        # Example: Get repository info
        print("📂 Testing GitHub API connection...")
        # This would work with a real repository
        print("   ✅ GitHub client initialized successfully")
        
    except Exception as e:
        print(f"   ❌ Error: {e}")

if __name__ == "__main__":
    print("🚀 README Agent - Example Usage")
    print("=" * 50)
    
    # Run examples
    try:
        example_analyze_diff()
        example_github_integration()
        
        print("\n✅ Examples completed successfully!")
        print("\n📚 Next steps:")
        print("   1. Set up your .env file with API keys")
        print("   2. Run 'python run.py' to start the server")
        print("   3. Visit http://localhost:8000/docs for API documentation")
        print("   4. Set up GitHub webhooks for automatic processing")
        
    except Exception as e:
        print(f"\n❌ Error running examples: {e}")
        print("   Make sure you have installed all dependencies:")
        print("   pip install -r requirements.txt")

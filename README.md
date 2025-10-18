# README Agent

An AI-powered agent that automatically analyzes code changes in GitHub repositories and updates README.md files accordingly. Built with FastAPI, LangGraph, and Groq LLM.

## Features

- 🤖 **AI-Powered Analysis**: Uses LangGraph and Groq LLM to analyze code diffs
- 🔄 **Automatic Updates**: Automatically suggests and applies README updates
- 📝 **GitHub Integration**: Works with GitHub webhooks, commits, and pull requests
- 🚀 **FastAPI Backend**: Modern, fast API with automatic documentation
- 🔧 **Configurable**: Easy configuration through environment variables
- 🧪 **Tested**: Includes comprehensive test suite

## Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   GitHub        │    │   FastAPI        │    │   LangGraph     │
│   Webhooks      │───▶│   Application    │───▶│   Agent         │
│   Commits/PRs   │    │                  │    │                 │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                │                        │
                                ▼                        ▼
                       ┌──────────────────┐    ┌─────────────────┐
                       │   GitHub API     │    │   Groq LLM      │
                       │   Client         │    │   Integration   │
                       └──────────────────┘    └─────────────────┘
```

## Quick Start

### Prerequisites

- Python 3.11+
- GitHub Personal Access Token
- Groq API Key

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd readme_agent
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   ```bash
   cp env.example .env
   # Edit .env with your credentials
   ```

4. **Run the application**
   ```bash
   python main.py
   ```

The API will be available at `http://localhost:8000`

## Configuration

Create a `.env` file with the following variables:

```env
# GitHub Configuration
GITHUB_TOKEN=your_github_token_here
GITHUB_WEBHOOK_SECRET=your_webhook_secret_here

# Groq API Configuration
GROQ_API_KEY=your_groq_api_key_here

# Server Configuration
HOST=0.0.0.0
PORT=8000
DEBUG=True

# Repository Configuration (optional)
DEFAULT_REPO_OWNER=your_username
DEFAULT_REPO_NAME=your_repo_name
```

### Getting API Keys

1. **GitHub Token**: Go to GitHub Settings → Developer settings → Personal access tokens
2. **Groq API Key**: Sign up at [Groq](https://console.groq.com/) and get your API key

## API Endpoints

### Webhook Endpoints

- `POST /webhook/github` - GitHub webhook handler for automatic processing

### Analysis Endpoints

- `POST /analyze/commit` - Analyze a specific commit
- `POST /analyze/repository` - Analyze recent commits in a repository

### Update Endpoints

- `POST /update-readme` - Update README with generated changes

### Utility Endpoints

- `GET /` - API information
- `GET /health` - Health check

## Usage Examples

### Analyze a Specific Commit

```bash
curl -X POST "http://localhost:8000/analyze/commit" \
  -H "Content-Type: application/json" \
  -d '{
    "owner": "username",
    "repo": "repository",
    "commit_sha": "abc123def456"
  }'
```

### Analyze Repository

```bash
curl -X POST "http://localhost:8000/analyze/repository" \
  -H "Content-Type: application/json" \
  -d '{
    "owner": "username",
    "repo": "repository",
    "branch": "main",
    "include_commits": 10
  }'
```

### Update README

```bash
curl -X POST "http://localhost:8000/update-readme" \
  -H "Content-Type: application/json" \
  -d '{
    "owner": "username",
    "repo": "repository",
    "updates": [...],
    "commit_message": "Auto-update README"
  }'
```

## GitHub Webhook Setup

1. Go to your repository settings
2. Navigate to Webhooks → Add webhook
3. Set payload URL to: `https://your-domain.com/webhook/github`
4. Set content type to: `application/json`
5. Select events: Pull requests, Pushes
6. Add webhook secret to your `.env` file

## How It Works

1. **Code Change Detection**: GitHub webhooks notify the agent of commits/PRs
2. **Diff Analysis**: LangGraph agent analyzes the code changes using Groq LLM
3. **Documentation Impact**: Agent determines what documentation needs updating
4. **README Generation**: Agent generates specific README update suggestions
5. **Automatic Updates**: Agent commits changes back to the repository

## Development

### Running Tests

```bash
python -m pytest tests/ -v
```

### Code Quality

```bash
flake8 . --count --select=E9,F63,F7,F82 --show-source --statistics
```

### Project Structure

```
readme_agent/
├── main.py              # FastAPI application
├── agent.py             # LangGraph agent
├── github_client.py     # GitHub API client
├── models.py            # Pydantic models
├── config.py            # Configuration management
├── requirements.txt     # Dependencies
├── tests/               # Test suite
├── .github/workflows/   # GitHub Actions
└── README.md           # This file
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

MIT License - see LICENSE file for details

## Support

For issues and questions:
- Create an issue in the repository
- Check the API documentation at `/docs` when running locally

## Roadmap

- [ ] Docker support
- [ ] Cloud deployment guides
- [ ] Advanced README templates
- [ ] Multi-language support
- [ ] Custom analysis rules
- [ ] Integration with other platforms (GitLab, Bitbucket)

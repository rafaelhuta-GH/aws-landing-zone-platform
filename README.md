# AWS Landing Zone Platform

Professional AWS Landing Zone generator with WAF scoring, multi-account orchestration, and CloudFormation template generation.

## Features

- **WAF Scoring Engine**: Evaluate your infrastructure against AWS Well-Architected Framework pillars
- **Multi-Account Orchestration**: Manage AWS Organizations with multiple accounts
- **CloudFormation Generation**: Auto-generate production-ready CloudFormation templates
- **Service Control Policies**: Implement guardrails across your organization
- **Professional UI**: Clean, intuitive interface for configuration management
- **REST API**: Full-featured API for programmatic access

## Quick Start

### Option 1: Docker Deployment (Recommended for Production)

**One-command deployment to AWS EC2:**

```bash
ssh -i terraform/landing-zone-key.pem ubuntu@32.195.99.76
wget https://raw.githubusercontent.com/rafaelhuta-GH/aws-landing-zone-platform/main/deploy/docker-deploy.sh && \
chmod +x docker-deploy.sh && \
sudo ./docker-deploy.sh
```

See [DOCKER_QUICK_START.md](DOCKER_QUICK_START.md) for details.

### Option 2: Local Development

#### Prerequisites

- Python 3.11+
- pip or poetry
- Git

#### Installation

1. Clone the repository:
```bash
git clone https://github.com/rafaelhuta-GH/aws-landing-zone-platform.git
cd aws-landing-zone-platform
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Configure environment:
```bash
cp .env.example .env
# Edit .env with your settings
```

5. Run the application:
```bash
python -m uvicorn src.app.main:app --reload
```

The API will be available at `http://localhost:8000`

## API Documentation

Once running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Deployment

### Docker Deployment (Production)

For deploying to AWS EC2 with Docker:

1. **Quick Start**: See [DOCKER_QUICK_START.md](DOCKER_QUICK_START.md)
2. **Full Guide**: See [deploy/DOCKER_DEPLOYMENT.md](deploy/DOCKER_DEPLOYMENT.md)

Key features:
- One-command deployment
- Automatic Docker installation
- PostgreSQL database
- Nginx reverse proxy
- Auto-start with systemd
- Health checks and monitoring

### Traditional Deployment

For deploying with native Python installation:

See [deploy/AWS_DEPLOYMENT.md](deploy/AWS_DEPLOYMENT.md)

## Project Structure

```
src/
├── app/
│   ├── models/          # Database models
│   ├── services/        # Business logic
│   ├── routes/          # API endpoints
│   ├── schemas/         # Pydantic schemas
│   ├── config.py        # Configuration
│   ├── database.py      # Database setup
│   └── main.py          # FastAPI app
├── __init__.py
tests/                   # Test suite
docs/                    # Documentation
```

## Development

### Install dev dependencies:
```bash
pip install -r requirements-dev.txt
```

### Run tests:
```bash
pytest
```

### Code formatting:
```bash
black src/
isort src/
```

### Linting:
```bash
flake8 src/
mypy src/
```

## Architecture

### WAF Scoring Engine

Evaluates infrastructure across 6 pillars:
- **Operational Excellence** (OE)
- **Security** (SEC)
- **Reliability** (REL)
- **Performance Efficiency** (PERF)
- **Cost Optimization** (COST)
- **Sustainability** (SUS)

### Template Generation

Generates CloudFormation templates for:
- AWS Organizations setup
- Service Control Policies
- Account creation
- VPC and networking
- Log Archive
- Audit account
- Transit Gateway
- IAM roles and backup

## Configuration

Edit `.env` to customize:
- Database URL
- Secret key
- CORS origins
- AWS region
- Server host/port

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests and linting
5. Submit a pull request

## License

Apache License 2.0 - See LICENSE file for details

## Support

For issues, questions, or suggestions, please open an issue on GitHub.

## Author

Rafael Oliva - rafael.oliva@softwareone.com

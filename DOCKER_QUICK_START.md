# Docker Quick Start Guide

## One-Command Deployment

```bash
# SSH into EC2
ssh -i terraform/landing-zone-key.pem ubuntu@32.195.99.76

# Download and run deployment script
wget https://raw.githubusercontent.com/rafaelhuta-GH/aws-landing-zone-platform/main/deploy/docker-deploy.sh && \
chmod +x docker-deploy.sh && \
sudo ./docker-deploy.sh
```

**That's it!** The script handles everything:
- Docker installation
- Repository cloning
- Image building
- Container startup
- Database initialization
- Nginx setup
- Auto-start configuration

## Access Application

After deployment completes:

- **API**: http://32.195.99.76
- **Docs**: http://32.195.99.76/docs
- **ReDoc**: http://32.195.99.76/redoc

**Default Credentials:**
- Username: `admswon`
- Password: `123456`

## Common Commands

```bash
cd /opt/landing-zone

# View status
docker-compose ps

# View logs
docker-compose logs -f api

# Restart
docker-compose restart

# Stop
docker-compose down

# Start
docker-compose up -d

# Update from GitHub
git pull origin main && docker-compose build && docker-compose up -d
```

## Troubleshooting

### Check if containers are running
```bash
docker-compose ps
```

### View detailed logs
```bash
docker-compose logs -f api
```

### Restart everything
```bash
docker-compose down && docker-compose up -d
```

### Test API
```bash
curl http://localhost:8000/health
```

## Full Documentation

See [DOCKER_DEPLOYMENT.md](deploy/DOCKER_DEPLOYMENT.md) for comprehensive guide.

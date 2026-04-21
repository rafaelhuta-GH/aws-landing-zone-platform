# Docker Deployment Guide

This guide covers deploying the AWS Landing Zone Platform using Docker and Docker Compose.

## Why Docker?

- **Consistency**: Same environment across development, testing, and production
- **Simplicity**: No need to install Python, PostgreSQL, or other dependencies
- **Isolation**: Each service runs in its own container
- **Scalability**: Easy to scale and manage multiple instances
- **Reliability**: Automatic restart and health checks

## Prerequisites

- EC2 instance running Ubuntu 20.04 LTS or later
- SSH access to the instance
- Git installed on local machine
- At least 2GB RAM and 10GB disk space

## Quick Start

### Step 1: SSH into EC2 Instance

```bash
ssh -i terraform/landing-zone-key.pem ubuntu@32.195.99.76
```

### Step 2: Download and Run Docker Deployment Script

```bash
# Download the deployment script
wget https://raw.githubusercontent.com/rafaelhuta-GH/aws-landing-zone-platform/main/deploy/docker-deploy.sh

# Make it executable
chmod +x docker-deploy.sh

# Run the deployment (this will take 5-10 minutes)
sudo ./docker-deploy.sh
```

The script will:
1. Update system packages
2. Install Docker and Docker Compose
3. Clone the repository
4. Build Docker images
5. Start containers (API + PostgreSQL)
6. Initialize the database
7. Setup Nginx reverse proxy
8. Configure auto-start with systemd

### Step 3: Verify Deployment

```bash
# Check container status
cd /opt/landing-zone
docker-compose ps

# Test API
curl http://localhost:8000/health

# View logs
docker-compose logs -f api
```

## Accessing the Application

After deployment, the application is available at:

- **API**: http://32.195.99.76
- **API Docs (Swagger)**: http://32.195.99.76/docs
- **ReDoc**: http://32.195.99.76/redoc

## Default Credentials

- **Username**: admswon
- **Password**: 123456

⚠️ **Change these credentials immediately in production!**

## Common Docker Commands

### View Logs

```bash
cd /opt/landing-zone

# View API logs
docker-compose logs -f api

# View database logs
docker-compose logs -f postgres

# View last 100 lines
docker-compose logs --tail=100 api
```

### Check Status

```bash
cd /opt/landing-zone

# List all containers
docker-compose ps

# Check container details
docker-compose ps api

# View resource usage
docker stats
```

### Restart Services

```bash
cd /opt/landing-zone

# Restart API
docker-compose restart api

# Restart database
docker-compose restart postgres

# Restart all services
docker-compose restart

# Full restart (stop and start)
docker-compose down
docker-compose up -d
```

### Stop/Start Services

```bash
cd /opt/landing-zone

# Stop all services
docker-compose down

# Start all services
docker-compose up -d

# Stop specific service
docker-compose stop api

# Start specific service
docker-compose start api
```

### Execute Commands in Container

```bash
cd /opt/landing-zone

# Run Python command
docker-compose exec api python -c "print('Hello')"

# Access database
docker-compose exec postgres psql -U lz_user -d lz_platform

# Run shell in container
docker-compose exec api /bin/bash
```

## Updating the Application

### Method 1: Using Git Pull

```bash
cd /opt/landing-zone

# Pull latest changes
git pull origin main

# Rebuild images
docker-compose build

# Restart services
docker-compose up -d
```

### Method 2: Using Update Script

```bash
# Download update script
wget https://raw.githubusercontent.com/rafaelhuta-GH/aws-landing-zone-platform/main/deploy/docker-update.sh

chmod +x docker-update.sh
sudo ./docker-update.sh
```

## Database Management

### Backup Database

```bash
cd /opt/landing-zone

# Create backup
docker-compose exec -T postgres pg_dump -U lz_user lz_platform > backup.sql

# Compress backup
gzip backup.sql

# Upload to S3
aws s3 cp backup.sql.gz s3://your-backup-bucket/
```

### Restore Database

```bash
cd /opt/landing-zone

# Download backup from S3
aws s3 cp s3://your-backup-bucket/backup.sql.gz .

# Decompress
gunzip backup.sql.gz

# Restore database
docker-compose exec -T postgres psql -U lz_user lz_platform < backup.sql
```

### Access Database

```bash
cd /opt/landing-zone

# Connect to PostgreSQL
docker-compose exec postgres psql -U lz_user -d lz_platform

# Common commands:
# \dt              - List tables
# \du              - List users
# SELECT * FROM users;  - Query users
# \q               - Exit
```

## Environment Configuration

Edit `/opt/landing-zone/.env` to configure:

```bash
# Application settings
DEBUG=False
LOG_LEVEL=INFO

# Security (CHANGE IN PRODUCTION!)
SECRET_KEY=your-secret-key-change-in-production

# Database connection
DATABASE_URL=postgresql://lz_user:lz_password_secure@postgres:5432/lz_platform
```

After changes, restart the application:

```bash
cd /opt/landing-zone
docker-compose restart api
```

## Troubleshooting

### Containers won't start

```bash
# Check logs
docker-compose logs

# Check Docker daemon
sudo systemctl status docker

# Restart Docker
sudo systemctl restart docker

# Try again
docker-compose up -d
```

### Port already in use

```bash
# Find process using port 8000
sudo lsof -i :8000

# Kill the process
sudo kill -9 <PID>

# Or restart Docker
docker-compose restart
```

### Database connection error

```bash
# Check database container
docker-compose logs postgres

# Verify database is running
docker-compose ps postgres

# Check database connectivity
docker-compose exec api python -c "from src.app.database import engine; print(engine.connect())"
```

### API not responding

```bash
# Check API logs
docker-compose logs -f api

# Check if container is running
docker-compose ps api

# Restart API
docker-compose restart api

# Check health endpoint
curl http://localhost:8000/health
```

### Out of disk space

```bash
# Check disk usage
df -h

# Clean up Docker
docker system prune -a

# Remove unused volumes
docker volume prune
```

## Performance Tuning

### Increase API Workers

Edit `docker-compose.yml` and change the API command:

```yaml
command: uvicorn src.app.main:app --host 0.0.0.0 --port 8000 --workers 8
```

Then restart:

```bash
docker-compose restart api
```

### Increase Database Resources

Edit `docker-compose.yml` and add resource limits:

```yaml
postgres:
  # ... other config ...
  deploy:
    resources:
      limits:
        cpus: '2'
        memory: 2G
      reservations:
        cpus: '1'
        memory: 1G
```

## Security Considerations

### Change Default Credentials

```bash
# SSH into instance
ssh -i terraform/landing-zone-key.pem ubuntu@32.195.99.76

# Update .env file
nano /opt/landing-zone/.env

# Change SECRET_KEY
# Restart application
cd /opt/landing-zone
docker-compose restart api
```

### Enable HTTPS

```bash
# Install Certbot
sudo apt-get install certbot python3-certbot-nginx

# Get SSL certificate
sudo certbot certonly --nginx -d your-domain.com

# Update Nginx configuration
sudo nano /etc/nginx/sites-available/lz-platform

# Add SSL configuration and restart
sudo systemctl restart nginx
```

### Security Groups

Ensure your EC2 security group allows:
- Port 22 (SSH) - from your IP only
- Port 80 (HTTP) - from anywhere
- Port 443 (HTTPS) - from anywhere
- Port 5432 (PostgreSQL) - from localhost only

## Monitoring

### View Real-time Metrics

```bash
# CPU and memory usage
docker stats

# Detailed container info
docker inspect lz-platform-api
```

### Setup Log Rotation

```bash
# Create log rotation config
sudo tee /etc/docker/daemon.json > /dev/null << 'EOF'
{
  "log-driver": "json-file",
  "log-opts": {
    "max-size": "10m",
    "max-file": "3"
  }
}
EOF

# Restart Docker
sudo systemctl restart docker
```

## Useful Commands Reference

```bash
# Navigate to app directory
cd /opt/landing-zone

# View all containers
docker-compose ps

# View logs
docker-compose logs -f api

# Restart services
docker-compose restart

# Stop services
docker-compose down

# Start services
docker-compose up -d

# Rebuild images
docker-compose build

# Execute command in container
docker-compose exec api python -c "print('test')"

# Access database
docker-compose exec postgres psql -U lz_user -d lz_platform

# Check disk usage
df -h

# Check memory usage
free -h

# View running processes
ps aux | grep docker
```

## Support

For issues or questions:
1. Check logs: `docker-compose logs -f`
2. Review troubleshooting section above
3. Open an issue on GitHub
4. Contact the development team

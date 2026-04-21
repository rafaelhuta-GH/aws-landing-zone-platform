#!/bin/bash

set -e

echo "=========================================="
echo "AWS Landing Zone Platform - Docker Deploy"
echo "=========================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Configuration
APP_DIR="/opt/landing-zone"
REPO_URL="https://github.com/rafaelhuta-GH/aws-landing-zone-platform.git"
BRANCH="main"

# Functions
log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Step 1: Update system
log_info "Updating system packages..."
sudo apt-get update
sudo apt-get upgrade -y

# Step 2: Install Docker and Docker Compose
log_info "Installing Docker and Docker Compose..."

# Remove old Docker versions
sudo apt-get remove -y docker docker-engine docker.io containerd runc 2>/dev/null || true

# Install Docker from official repository
sudo apt-get install -y \
    apt-transport-https \
    ca-certificates \
    curl \
    gnupg \
    lsb-release

# Add Docker GPG key
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /usr/share/keyrings/docker-archive-keyring.gpg

# Add Docker repository
echo \
  "deb [arch=amd64 signed-by=/usr/share/keyrings/docker-archive-keyring.gpg] https://download.docker.com/linux/ubuntu \
  $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

# Update and install Docker
sudo apt-get update
sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin

# Install Docker Compose (standalone)
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Add ubuntu user to docker group
sudo usermod -aG docker ubuntu

log_info "Docker installed successfully"

# Step 3: Clone or update repository
log_info "Setting up application directory..."

if [ -d "$APP_DIR" ]; then
    log_warn "Application directory already exists, updating..."
    cd "$APP_DIR"
    sudo -u ubuntu git pull origin "$BRANCH"
else
    log_info "Cloning repository..."
    sudo mkdir -p "$APP_DIR"
    sudo chown ubuntu:ubuntu "$APP_DIR"
    cd "$APP_DIR"
    sudo -u ubuntu git clone -b "$BRANCH" "$REPO_URL" .
fi

# Step 4: Create .env file if it doesn't exist
log_info "Setting up environment configuration..."

if [ ! -f "$APP_DIR/.env" ]; then
    cat > "$APP_DIR/.env" << 'EOF'
DEBUG=False
LOG_LEVEL=INFO
SECRET_KEY=your-secret-key-change-in-production
DATABASE_URL=postgresql://lz_user:lz_password_secure@postgres:5432/lz_platform
EOF
    log_warn "Created .env file - please update SECRET_KEY in production"
else
    log_info ".env file already exists"
fi

# Step 5: Build and start Docker containers
log_info "Building Docker images..."
cd "$APP_DIR"
sudo -u ubuntu docker-compose build

log_info "Starting Docker containers..."
sudo -u ubuntu docker-compose up -d

# Step 6: Wait for services to be ready
log_info "Waiting for services to be ready..."
sleep 10

# Step 7: Initialize database
log_info "Initializing database..."
sudo -u ubuntu docker-compose exec -T api python -m src.app.init_db

# Step 8: Verify deployment
log_info "Verifying deployment..."

# Check if containers are running
if sudo -u ubuntu docker-compose ps | grep -q "lz-platform-api"; then
    log_info "API container is running"
else
    log_error "API container failed to start"
    exit 1
fi

if sudo -u ubuntu docker-compose ps | grep -q "lz-platform-db"; then
    log_info "Database container is running"
else
    log_error "Database container failed to start"
    exit 1
fi

# Test API health
log_info "Testing API health..."
sleep 5
if curl -f http://localhost:8000/health > /dev/null 2>&1; then
    log_info "API is responding correctly"
else
    log_warn "API health check failed, checking logs..."
    sudo -u ubuntu docker-compose logs api
fi

# Step 9: Setup Nginx reverse proxy
log_info "Setting up Nginx reverse proxy..."

sudo apt-get install -y nginx

# Create Nginx configuration
sudo tee /etc/nginx/sites-available/lz-platform > /dev/null << 'EOF'
upstream lz_api {
    server localhost:8000;
}

server {
    listen 80;
    server_name _;

    client_max_body_size 10M;

    location / {
        proxy_pass http://lz_api;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_redirect off;
    }

    location /health {
        proxy_pass http://lz_api/health;
        access_log off;
    }
}
EOF

# Enable site
sudo ln -sf /etc/nginx/sites-available/lz-platform /etc/nginx/sites-enabled/lz-platform
sudo rm -f /etc/nginx/sites-enabled/default

# Test and restart Nginx
sudo nginx -t
sudo systemctl restart nginx
sudo systemctl enable nginx

log_info "Nginx configured and started"

# Step 10: Setup auto-start with systemd
log_info "Setting up auto-start with systemd..."

sudo tee /etc/systemd/system/lz-platform.service > /dev/null << EOF
[Unit]
Description=AWS Landing Zone Platform
After=docker.service
Requires=docker.service

[Service]
Type=oneshot
RemainAfterExit=yes
WorkingDirectory=$APP_DIR
User=ubuntu
ExecStart=/usr/local/bin/docker-compose up -d
ExecStop=/usr/local/bin/docker-compose down
Restart=on-failure
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl daemon-reload
sudo systemctl enable lz-platform

log_info "Systemd service configured"

# Step 11: Display summary
echo ""
echo "=========================================="
echo -e "${GREEN}Deployment Complete!${NC}"
echo "=========================================="
echo ""
echo "Application Details:"
echo "  - API URL: http://32.195.99.76"
echo "  - API Docs: http://32.195.99.76/docs"
echo "  - ReDoc: http://32.195.99.76/redoc"
echo ""
echo "Default Credentials:"
echo "  - Username: admswon"
echo "  - Password: 123456"
echo ""
echo "Useful Commands:"
echo "  - View logs: docker-compose logs -f api"
echo "  - Check status: docker-compose ps"
echo "  - Restart: docker-compose restart"
echo "  - Stop: docker-compose down"
echo ""
echo "Next Steps:"
echo "  1. Change default credentials in production"
echo "  2. Update SECRET_KEY in .env file"
echo "  3. Configure SSL/TLS certificate"
echo "  4. Setup database backups"
echo ""
echo "=========================================="

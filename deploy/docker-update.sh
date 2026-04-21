#!/bin/bash

set -e

echo "=========================================="
echo "AWS Landing Zone Platform - Docker Update"
echo "=========================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Configuration
APP_DIR="/opt/landing-zone"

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

# Check if app directory exists
if [ ! -d "$APP_DIR" ]; then
    log_error "Application directory not found at $APP_DIR"
    exit 1
fi

cd "$APP_DIR"

# Step 1: Pull latest changes
log_info "Pulling latest changes from GitHub..."
sudo -u ubuntu git pull origin main

# Step 2: Rebuild Docker images
log_info "Rebuilding Docker images..."
sudo -u ubuntu docker-compose build

# Step 3: Restart services
log_info "Restarting services..."
sudo -u ubuntu docker-compose down
sudo -u ubuntu docker-compose up -d

# Step 4: Wait for services
log_info "Waiting for services to be ready..."
sleep 10

# Step 5: Verify deployment
log_info "Verifying deployment..."

if sudo -u ubuntu docker-compose ps | grep -q "lz-platform-api"; then
    log_info "API container is running"
else
    log_error "API container failed to start"
    sudo -u ubuntu docker-compose logs api
    exit 1
fi

# Test API health
log_info "Testing API health..."
if curl -f http://localhost:8000/health > /dev/null 2>&1; then
    log_info "API is responding correctly"
else
    log_warn "API health check failed, checking logs..."
    sudo -u ubuntu docker-compose logs api
fi

echo ""
echo "=========================================="
echo -e "${GREEN}Update Complete!${NC}"
echo "=========================================="
echo ""
echo "Useful Commands:"
echo "  - View logs: docker-compose logs -f api"
echo "  - Check status: docker-compose ps"
echo "  - Restart: docker-compose restart"
echo ""

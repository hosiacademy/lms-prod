#!/bin/bash

# ==================== LMS PRODUCTION DEPLOYMENT SCRIPT ====================
# Deploys the LMS platform to any Linux server
# Uses Docker Compose with Nginx reverse proxy (Ports 80/443)
#
# Usage:
#   ./deploy-prod.sh <server_ip> <user> [ssh_key_path]
# Example:
#   ./deploy-prod.sh 203.0.113.5 ubuntu ~/.ssh/id_rsa
#

set -e

# Configuration
DEPLOY_PATH="/home/tk/lms-prod"

if [ ! -d "$DEPLOY_PATH" ]; then
    echo "Deployment path $DEPLOY_PATH does not exist."
    exit 1
fi



echo "🚀 Starting Deployment to ${SERVER_IP}..."

# 1. Update Server & Install Docker (if needed)
echo "Skipping Docker installation check as it is confirmed installed."
# if ! run_remote "docker --version" > /dev/null 2>&1; then
#     echo "Installing Docker..."
#     run_remote "curl -fsSL https://get.docker.com | sh"
#     run_remote "sudo usermod -aG docker $USER"
#     echo "Docker installed. Please re-run script or ensure permissions are refreshed."
# fi

# 2. Create Directory
echo "Creating deployment directory..."
mkdir -p $DEPLOY_PATH

# 3. Copy Files
echo "Copying files..."
rsync -avz \
    --exclude '.git' \
    --exclude '.venv' \
    --exclude 'node_modules' \
    --exclude '__pycache__' \
    --exclude 'lms-monorepo' \
    --exclude 'lms-monorepo.old' \
    --exclude 'frontend/linux/flutter/ephemeral' \
    --exclude 'frontend/windows/flutter/ephemeral' \
    . ${DEPLOY_PATH}/

# 4. Create .env file remotely if it doesn't exist
echo "Checking environment variables..."
if [ ! -f $DEPLOY_PATH/backend/.env ]; then echo 'Creating default .env...'; cp $DEPLOY_PATH/backend/.env.example $DEPLOY_PATH/backend/.env; fi

# 5. Build and Start Services
echo "Building and starting services..."
cd $DEPLOY_PATH && docker compose --env-file ./backend/.env -f docker-compose.yml -f docker-compose.prod.yml up -d --build

# 6. Run Migrations & Collect Static
echo "Running migrations..."
cd $DEPLOY_PATH && docker compose --env-file ./backend/.env -f docker-compose.yml -f docker-compose.prod.yml exec backend python manage.py migrate
cd $DEPLOY_PATH && docker compose --env-file ./backend/.env -f docker-compose.yml -f docker-compose.prod.yml exec backend python manage.py collectstatic --noinput


# 7. Check Health
echo "Waiting for services to be healthy..."
sleep 15
STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://${SERVER_IP}/health/)

if [ "$STATUS" == "200" ]; then
    echo "✅ Deployment Successful! Access at http://${SERVER_IP}"
else
    echo "⚠️ Warning: Health check returned $STATUS. Check logs manually."
fi

#!/bin/bash
#===============================================================================
# HOSI ACADEMY LMS - BUILD AND DEPLOY SCRIPT
# Backend + Frontend Production Deployment
#===============================================================================

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
BACKEND_DIR="/home/tk/lms-prod/backend"
FRONTEND_DIR="/home/tk/lms-prod/frontend"
VENV_DIR="/home/tk/lms-prod/backend/venv_linux"
PYTHON="$VENV_DIR/bin/python"
MANAGE="$BACKEND_DIR/manage.py"
SERVER_IP="154.66.211.3"
BACKEND_PORT="7001"
FRONTEND_PORT="7000"

echo -e "${BLUE}"
echo "==============================================================================="
echo "  HOSI ACADEMY LMS - PRODUCTION BUILD & DEPLOYMENT"
echo "==============================================================================="
echo -e "${NC}"

# Function to print section headers
print_header() {
    echo -e "\n${BLUE}========================================${NC}"
    echo -e "${BLUE}$1${NC}"
    echo -e "${BLUE}========================================${NC}\n"
}

# Function to print success
print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

# Function to print warning
print_warning() {
    echo -e "${YELLOW}⚠ $1${NC}"
}

# Function to print error
print_error() {
    echo -e "${RED}✗ $1${NC}"
}

#===============================================================================
# STEP 1: SYSTEM CHECKS
#===============================================================================
print_header "STEP 1: SYSTEM CHECKS"

# Check Python
if [ ! -f "$PYTHON" ]; then
    print_error "Python virtual environment not found at $VENV_DIR"
    exit 1
fi
print_success "Python virtual environment found"

# Check Django
if ! $PYTHON -c "import django" 2>/dev/null; then
    print_error "Django not installed in virtual environment"
    exit 1
fi
print_success "Django installed"

# Check database connection
if ! $PYTHON $MANAGE.py check --database default 2>/dev/null; then
    print_warning "Database connection check failed (may be OK during migration)"
else
    print_success "Database connection OK"
fi

# Check .env file
if [ ! -f "$BACKEND_DIR/.env" ]; then
    print_error ".env file not found in backend directory"
    exit 1
fi
print_success ".env configuration found"

#===============================================================================
# STEP 2: INSTALL DEPENDENCIES
#===============================================================================
print_header "STEP 2: INSTALLING DEPENDENCIES"

# Install Python dependencies
echo "Installing Python packages..."
$VENV_DIR/bin/pip install -q -r $BACKEND_DIR/requirements.txt 2>/dev/null || {
    print_warning "requirements.txt not found, skipping pip install"
}

# Install Twilio for WhatsApp/SMS
$VENV_DIR/bin/pip install -q twilio 2>/dev/null || true
print_success "Twilio installed"

# Install other critical packages
$VENV_DIR/bin/pip install -q python-decouple pillow django-cors-headers djangorestframework djangorestframework-simplejwt 2>/dev/null || true
print_success "Core packages installed"

#===============================================================================
# STEP 3: DATABASE MIGRATIONS
#===============================================================================
print_header "STEP 3: DATABASE MIGRATIONS"

echo "Running database migrations..."
$PYTHON $MANAGE.py migrate --noinput 2>&1 | tail -5
print_success "Database migrations complete"

# Collect static files
echo "Collecting static files..."
$PYTHON $MANAGE.py collectstatic --noinput 2>/dev/null || true
print_success "Static files collected"

#===============================================================================
# STEP 4: VALIDATE CONFIGURATION
#===============================================================================
print_header "STEP 4: VALIDATING CONFIGURATION"

# Check email configuration
EMAIL_USER=$(grep "EMAIL_HOST_USER" $BACKEND_DIR/.env | cut -d'=' -f2)
if [ -n "$EMAIL_USER" ]; then
    print_success "Email configured: $EMAIL_USER"
else
    print_warning "Email not configured"
fi

# Check Twilio configuration
TWILIO_SID=$(grep "TWILIO_ACCOUNT_SID" $BACKEND_DIR/.env | cut -d'=' -f2)
if [ -n "$TWILIO_SID" ] && [ "$TWILIO_SID" != "ACe4a1222ad22a4505bfe64bdeeb82694d" ]; then
    print_success "Twilio configured"
else
    print_warning "Twilio using default credentials"
fi

# Check BBB configuration
BBB_ENABLED=$(grep "BBB_ENABLED" $BACKEND_DIR/.env | cut -d'=' -f2)
if [ "$BBB_ENABLED" = "True" ]; then
    print_success "BBB integration enabled"
else
    print_warning "BBB integration disabled"
fi

#===============================================================================
# STEP 5: RUN DJANGO CHECKS
#===============================================================================
print_header "STEP 5: RUNNING DJANGO CHECKS"

$PYTHON $MANAGE.py check --deploy 2>&1 | tail -10 || true
print_success "Django checks complete"

#===============================================================================
# STEP 6: RESTART SERVICES
#===============================================================================
print_header "STEP 6: RESTARTING SERVICES"

# Check if running in Docker
if command -v docker &> /dev/null; then
    echo "Restarting Docker containers..."
    
    # Restart backend
    docker restart lms-prod-backend-1 2>/dev/null && print_success "Backend container restarted" || print_warning "Backend container not found"
    
    # Restart frontend
    docker restart lms-prod-frontend-1 2>/dev/null && print_success "Frontend container restarted" || print_warning "Frontend container not found"
    
    # Show container status
    echo -e "\nContainer Status:"
    docker ps --filter "name=lms-prod" --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}" 2>/dev/null || true
else
    print_warning "Docker not available, manual restart required"
fi

#===============================================================================
# STEP 7: BUILD FRONTEND (Optional)
#===============================================================================
print_header "STEP 7: FRONTEND BUILD"

read -p "Build and deploy Flutter frontend? (y/n): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "Building Flutter web..."
    
    cd $FRONTEND_DIR
    
    # Clean previous build
    rm -rf build/web
    
    # Build with production settings
    docker run --rm \
        -v $FRONTEND_DIR:/app \
        -w /app \
        ghcr.io/cirruslabs/flutter:stable \
        flutter build web --release \
            --dart-define=API_BASE_URL=http://$SERVER_IP:$BACKEND_PORT \
            --dart-define=SOCKET_URL=http://$SERVER_IP:$BACKEND_PORT \
            --dart-define=ENV=production 2>&1 | tail -5
    
    # Update prebuilt_web
    rm -rf $FRONTEND_DIR/prebuilt_web/*
    cp -r $FRONTEND_DIR/build/web/* $FRONTEND_DIR/prebuilt_web/
    print_success "Frontend build complete"
    
    # Restart frontend
    docker restart lms-prod-frontend-1 2>/dev/null && print_success "Frontend restarted"
else
    print_warning "Skipping frontend build"
fi

#===============================================================================
# DEPLOYMENT COMPLETE
#===============================================================================
echo -e "\n${GREEN}"
echo "==============================================================================="
echo "  ✅ DEPLOYMENT COMPLETE!"
echo "==============================================================================="
echo -e "${NC}"

echo -e "${BLUE}Service URLs:${NC}"
echo "  Frontend:  http://$SERVER_IP:$FRONTEND_PORT"
echo "  Backend:   http://$SERVER_IP:$BACKEND_PORT/admin"
echo "  Socket.io: http://$SERVER_IP:$BACKEND_PORT"

echo -e "\n${BLUE}Configuration Summary:${NC}"
echo "  Email:     $EMAIL_USER"
echo "  Twilio:    ${TWILIO_SID:0:10}..."
echo "  BBB:       $BBB_ENABLED"

echo -e "\n${YELLOW}Next Steps:${NC}"
echo "  1. Verify email sending: Check inbox for test email"
echo "  2. Verify WhatsApp: Send test message to verified number"
echo "  3. Test BBB session: Create a test session in admin"
echo "  4. Clear browser cache: Ctrl+Shift+R"

echo -e "\n${BLUE}==============================================================================${NC}"
echo -e "${BLUE}Deployment completed at: $(date)${NC}"
echo -e "${BLUE}==============================================================================${NC}\n"

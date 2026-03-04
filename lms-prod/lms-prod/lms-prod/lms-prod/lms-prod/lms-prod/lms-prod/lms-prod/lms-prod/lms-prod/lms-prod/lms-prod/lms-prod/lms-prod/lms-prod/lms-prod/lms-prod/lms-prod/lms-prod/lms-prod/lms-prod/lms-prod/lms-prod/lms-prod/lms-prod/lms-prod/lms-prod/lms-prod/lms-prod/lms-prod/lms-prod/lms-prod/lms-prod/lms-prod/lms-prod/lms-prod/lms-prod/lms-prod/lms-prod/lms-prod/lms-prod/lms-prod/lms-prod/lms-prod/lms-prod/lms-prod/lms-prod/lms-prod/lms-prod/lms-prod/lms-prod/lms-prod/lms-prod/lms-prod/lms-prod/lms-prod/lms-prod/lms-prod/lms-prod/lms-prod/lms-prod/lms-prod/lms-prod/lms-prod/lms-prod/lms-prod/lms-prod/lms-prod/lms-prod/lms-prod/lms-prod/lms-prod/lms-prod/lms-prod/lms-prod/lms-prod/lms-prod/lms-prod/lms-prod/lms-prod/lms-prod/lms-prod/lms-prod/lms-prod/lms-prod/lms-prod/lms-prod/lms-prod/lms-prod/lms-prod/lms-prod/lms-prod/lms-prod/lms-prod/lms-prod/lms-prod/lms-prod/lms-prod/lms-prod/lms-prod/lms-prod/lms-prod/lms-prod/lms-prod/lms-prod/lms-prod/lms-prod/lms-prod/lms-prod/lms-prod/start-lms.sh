#!/bin/bash
# LMS Quick Start Script

echo "=========================================="
echo "  Starting LMS Application"
echo "=========================================="

# Navigate to backend directory
cd /home/takawira/lms-monorepo/backend

# Activate virtual environment
source venv/bin/activate

# Check if PostgreSQL is running
if ! systemctl is-active --quiet postgresql; then
    echo "PostgreSQL is not running. Starting..."
    sudo systemctl start postgresql
fi

# Run migrations (optional, uncomment if needed)
# echo "Running migrations..."
# python manage.py migrate

# Start the server
echo "Starting Django development server..."
echo "Access the app at: http://localhost:8000"
echo "Admin panel at: http://localhost:8000/admin"
echo "Press CTRL+C to stop the server"
echo "=========================================="

python manage.py runserver

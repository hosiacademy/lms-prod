#!/bin/bash
# Seed Technical AI Learnership Programmes

echo "======================================"
echo "Seeding Learnership Programmes..."
echo "======================================"

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
elif [ -d "../venv" ]; then
    source ../venv/bin/activate
fi

# Run the management command
python manage.py seed_learnerships

echo ""
echo "======================================"
echo "Seeding complete!"
echo "======================================"

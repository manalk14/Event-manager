#!/bin/bash
# setup.sh – One-click backend setup
# Usage: bash setup.sh

echo "==============================="
echo "  EventManager – Backend Setup"
echo "==============================="

cd backend

echo ""
echo "→ Creating virtual environment..."
python3 -m venv venv

echo "→ Activating..."
source venv/bin/activate

echo "→ Installing requirements..."
pip install -r requirements.txt --quiet

echo "→ Running migrations..."
python manage.py makemigrations
python manage.py migrate

echo "→ Seeding initial data..."
python manage.py seed

echo ""
echo "✅ Setup complete!"
echo ""
echo "  Default teacher login:"
echo "    Username : teacher1"
echo "    Password : teacher123"
echo ""
echo "→ Starting server..."
python manage.py runserver

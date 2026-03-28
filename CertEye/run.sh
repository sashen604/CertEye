#!/bin/bash
# CertEye Quick Start Script
# Run this script to setup and start the CertEye application

set -e

echo "🔐 CertEye - Certificate Lifecycle Manager"
echo "=========================================="
echo ""

# Check Python installation
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

PYTHON_VERSION=$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
echo "✓ Python $PYTHON_VERSION found"

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔌 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📥 Installing dependencies..."
pip install -q -r requirements.txt

# Initialize database if needed
if [ ! -f "certeye.db" ]; then
    echo "🗄️  Initializing database..."
    python add_sample_data.py
    echo ""
fi

# Start the application
echo "🚀 Starting CertEye..."
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "✓ CertEye is running!"
echo ""
echo "📊 Dashboard: http://localhost:5000"
echo "📡 API: http://localhost:5000/api"
echo "🏥 Health: http://localhost:5000/api/health"
echo ""
echo "Press CTRL+C to stop the server"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

python app.py

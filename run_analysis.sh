#!/bin/bash
# Convenience script to run the codebase analyzer

echo "Codebase Knowledge Extraction Tool"
echo "==================================="
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "Error: .env file not found!"
    echo "Please create .env from .env.example and add your OpenAI API key"
    echo ""
    echo "  cp .env.example .env"
    echo "  # Edit .env and add your OPENAI_API_KEY"
    exit 1
fi

# Check if virtual environment is activated
if [ -z "$VIRTUAL_ENV" ]; then
    echo "Warning: Virtual environment not activated"
    echo "Activating .venv..."
    source .venv/bin/activate
fi

# Install dependencies if needed
echo "Checking dependencies..."
pip install -q -r requirements.txt

echo ""
echo "Starting analysis..."
echo ""

# Run the analyzer
python main.py

echo ""
echo "Done! Check codebase_knowledge.json for results."

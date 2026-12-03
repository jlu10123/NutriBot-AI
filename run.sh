#!/bin/bash
# Script to run the Food & Nutrition Streamlit Chatbot

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

if [ ! -d ".venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv .venv
    ./.venv/bin/pip install --upgrade pip
    ./.venv/bin/pip install -r requirements.txt
fi

if [ ! -f "food_nutrition_dataset.csv" ]; then
    echo "Preparing consolidated dataset..."
    ./.venv/bin/python prepare_dataset.py
fi

echo "Launching NutriBot Streamlit app..."
./.venv/bin/streamlit run app.py --server.port 8505


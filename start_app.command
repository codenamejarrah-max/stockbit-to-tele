#!/bin/bash

# Navigate to the directory where this script is located
cd "$(dirname "$0")"

echo "🚀 Starting News Extractor & Summarizer..."

# Activate virtual environment
if [ -d "venv" ]; then
    source venv/bin/activate
else
    echo "❌ Error: venv directory not found. Please ensure you have a virtual environment."
    exit 1
fi

# Run Streamlit in the background and open the browser
# --server.headless false ensures it opens the browser automatically
streamlit run app.py --server.headless false

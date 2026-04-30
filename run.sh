#!/bin/bash
echo "Installing dependencies if needed..."
pip install -r requirements.txt
echo "Starting backend server..."
echo "Please open index.html in your browser!"
python app.py

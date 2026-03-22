#!/bin/bash
echo "Starting CampusIQ..."
echo ""
echo "Starting backend on port 8000..."
cd backend
pip install -r requirements.txt -q
python -m uvicorn main:app --reload --port 8000
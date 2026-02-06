#!/bin/bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
echo ""
echo "Setup complete. Run the app with:"
echo "  sudo venv/bin/python3 app.py"

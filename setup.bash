#!/usr/bin/env bash

# Exit immediately if a command exits with a non-zero status
set -e

VENV_DIR=".venv"

# Check if ./venv directory exists
if [ -d "$VENV_DIR" ]; then
    echo "Virtual environment already exists at $VENV_DIR"
else
    # Create a new virtual environment
    python3 -m venv "$VENV_DIR"
    echo "Created virtual environment at $VENV_DIR"
fi

source "$VENV_DIR"/bin/activate

if command -v pip &> /dev/null; then
    echo "pip is installed."
else
    echo "pip could not be found. Please ensure pip is installed."
    exit 1
fi

pip install -r requirements.txt



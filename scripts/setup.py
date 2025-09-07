#!/usr/bin/env python3
"""
Setup script for Speech AI system
"""
import os
import subprocess
import sys
from pathlib import Path

def run_command(command, description):
    print(f"Running: {description}")
    try:
        subprocess.run(command, shell=True, check=True)
        print(f"✓ {description} completed successfully")
    except subprocess.CalledProcessError as e:
        print(f"✗ {description} failed: {e}")
        return False
    return True

def main():
    print("Speech AI Setup Script")
    print("=" * 50)
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("Error: Python 3.8 or higher is required")
        sys.exit(1)
    
    # Create directories
    directories = ["logs", "data", "uploads", "models"]
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"✓ Created directory: {directory}")
    
    # Install Python dependencies
    if not run_command("pip install -r requirements.txt", "Installing Python dependencies"):
        sys.exit(1)
    
    # Download spaCy model
    if not run_command("python -m spacy download en_core_web_sm", "Downloading spaCy English model"):
        print("Warning: spaCy model download failed. NLU may have limited functionality.")
    
    # Initialize database
    if not run_command("python -c 'from core.database import create_tables; create_tables()'", "Initializing database"):
        print("Warning: Database initialization failed.")
    
    # Create environment file
    if not os.path.exists('.env'):
        if os.path.exists('.env.example'):
            subprocess.run("cp .env.example .env", shell=True)
            print("✓ Created .env file from example")
        else:
            print("Warning: .env.example not found")
    
    print("\n" + "=" * 50)
    print("Setup completed!")
    print("\nNext steps:")
    print("1. Edit .env file with your configuration")
    print("2. Run: python -m uvicorn api.main:app --reload")
    print("3. Visit: http://localhost:8000/docs")
    print("\nFor production deployment:")
    print("- Use docker-compose up -d")
    print("- Configure nginx for SSL termination")

if __name__ == "__main__":
    main()
#!/usr/bin/env python3
"""
🚀 Quick Launch Script for Speech AI v2.0
Automatically checks system status and launches the application
"""

import subprocess
import sys
import time
import requests
import platform
from pathlib import Path

def check_ollama():
    """Check if Ollama is running and model is available"""
    try:
        # Check if Ollama is running
        response = requests.get("http://localhost:11434/api/version", timeout=3)
        if response.status_code != 200:
            return False, "Ollama API not responding"
        
        # Check if model is available
        model_response = requests.post("http://localhost:11434/api/show", 
                                     json={"name": "llama3.2:3b"}, 
                                     timeout=5)
        if model_response.status_code == 200:
            return True, "Ollama ready with llama3.2:3b"
        else:
            return False, "llama3.2:3b model not found"
            
    except requests.exceptions.RequestException:
        return False, "Ollama service not running"

def check_dependencies():
    """Check if core dependencies are installed"""
    required_packages = ["gradio", "aiohttp", "requests", "pydantic"]
    missing = []
    
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing.append(package)
    
    return len(missing) == 0, missing

def start_ollama():
    """Try to start Ollama service"""
    try:
        if platform.system() == "Windows":
            subprocess.Popen(["ollama", "serve"], 
                           stdout=subprocess.DEVNULL, 
                           stderr=subprocess.DEVNULL,
                           creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
        else:
            subprocess.Popen(["ollama", "serve"], 
                           stdout=subprocess.DEVNULL, 
                           stderr=subprocess.DEVNULL)
        
        print("🔄 Starting Ollama service...")
        time.sleep(5)  # Give it time to start
        return True
    except FileNotFoundError:
        return False
    except Exception:
        return False

def main():
    """Main launch function"""
    print("🎤 Speech AI v2.0 - Quick Launch")
    print("=" * 40)
    
    # Check if main app exists
    if not Path("main.py").exists():
        print("❌ main.py not found in current directory")
        print("Please make sure you're in the Speech_AI2 directory")
        return False
    
    # Check dependencies
    deps_ok, missing = check_dependencies()
    if not deps_ok:
        print(f"❌ Missing dependencies: {', '.join(missing)}")
        print(f"Install with: pip install {' '.join(missing)}")
        return False
    else:
        print("✅ Core dependencies installed")
    
    # Check Ollama status
    ollama_ok, ollama_msg = check_ollama()
    
    if not ollama_ok:
        print(f"⚠️  {ollama_msg}")
        
        if "not running" in ollama_msg.lower():
            print("🔄 Attempting to start Ollama...")
            if start_ollama():
                # Check again after starting
                time.sleep(3)
                ollama_ok, ollama_msg = check_ollama()
                if ollama_ok:
                    print(f"✅ {ollama_msg}")
                else:
                    print("❌ Failed to start Ollama automatically")
                    print("Please run 'ollama serve' manually in another terminal")
                    return False
            else:
                print("❌ Could not start Ollama")
                print("Setup required:")
                print("  1. Install Ollama: https://ollama.ai/download")
                print("  2. Run: ollama serve")
                print("  3. Run: ollama pull llama3.2:3b")
                return False
        
        elif "model not found" in ollama_msg.lower():
            print("🔄 Installing llama3.2:3b model...")
            try:
                subprocess.run(["ollama", "pull", "llama3.2:3b"], check=True)
                print("✅ Model installed successfully")
            except subprocess.CalledProcessError:
                print("❌ Failed to install model")
                print("Please run: ollama pull llama3.2:3b")
                return False
            except FileNotFoundError:
                print("❌ Ollama command not found")
                return False
    else:
        print(f"✅ {ollama_msg}")
    
    # Check for optional voice dependencies
    voice_available = True
    try:
        import torch
        import whisper
        print("✅ Voice processing available (CUDA:", torch.cuda.is_available(), ")")
    except ImportError:
        print("⚠️  Voice processing not available (install torch, whisper, TTS for voice features)")
        voice_available = False
    
    print("\n🚀 Launching Speech AI v2.0...")
    print("📍 Web interface: http://localhost:7860")
    
    if voice_available:
        print("🎤 Features: Text chat + Voice interaction")
    else:
        print("💬 Features: Text chat (install voice dependencies for full features)")
    
    print("\n⚡ Press Ctrl+C to stop the application\n")
    
    # Launch main application
    try:
        subprocess.run([sys.executable, "main.py"])
        return True
    except KeyboardInterrupt:
        print("\n👋 Application stopped")
        return True
    except Exception as e:
        print(f"\n❌ Launch failed: {e}")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
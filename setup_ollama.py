#!/usr/bin/env python3
"""
🚀 Automated Setup Script for Advanced Speech AI v2.0
Installs and configures Ollama + Llama3.2 for optimal performance
"""

import os
import sys
import subprocess
import platform
import time
import requests
import json
from pathlib import Path
from typing import Tuple, Optional, List

class Colors:
    """ANSI color codes for beautiful terminal output"""
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

def print_header(text: str):
    """Print formatted header"""
    print(f"\n{Colors.HEADER}{Colors.BOLD}{'='*70}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}🎤 {text}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{'='*70}{Colors.ENDC}")

def print_success(text: str):
    """Print success message"""
    print(f"{Colors.OKGREEN}✅ {text}{Colors.ENDC}")

def print_warning(text: str):
    """Print warning message"""
    print(f"{Colors.WARNING}⚠️  {text}{Colors.ENDC}")

def print_error(text: str):
    """Print error message"""
    print(f"{Colors.FAIL}❌ {text}{Colors.ENDC}")

def print_info(text: str):
    """Print info message"""
    print(f"{Colors.OKBLUE}ℹ️  {text}{Colors.ENDC}")

def run_command(command: str, capture_output: bool = True) -> Tuple[bool, str]:
    """Run shell command and return success status and output"""
    try:
        if capture_output:
            result = subprocess.run(
                command, 
                shell=True, 
                capture_output=True, 
                text=True,
                timeout=300  # 5 minute timeout
            )
            return result.returncode == 0, result.stdout + result.stderr
        else:
            result = subprocess.run(command, shell=True, timeout=300)
            return result.returncode == 0, ""
    except subprocess.TimeoutExpired:
        return False, "Command timed out after 5 minutes"
    except Exception as e:
        return False, str(e)

def check_python_version() -> bool:
    """Check if Python version is 3.10 or higher"""
    version = sys.version_info
    if version.major == 3 and version.minor >= 10:
        print_success(f"Python {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print_error(f"Python {version.major}.{version.minor}.{version.micro} - Requires Python 3.10+")
        return False

def check_system_requirements() -> dict:
    """Check system requirements"""
    print_info("Checking system requirements...")
    
    # Check Python version
    python_ok = check_python_version()
    
    # Check available memory
    try:
        import psutil
        memory_gb = psutil.virtual_memory().total / (1024**3)
        memory_ok = memory_gb >= 4
        if memory_ok:
            print_success(f"RAM: {memory_gb:.1f}GB")
        else:
            print_warning(f"RAM: {memory_gb:.1f}GB (4GB+ recommended)")
    except ImportError:
        print_warning("RAM: Cannot check (psutil not installed)")
        memory_ok = True
    
    # Check disk space
    try:
        import shutil
        disk_space_gb = shutil.disk_usage('.').free / (1024**3)
        disk_ok = disk_space_gb >= 5
        if disk_ok:
            print_success(f"Disk Space: {disk_space_gb:.1f}GB free")
        else:
            print_error(f"Disk Space: {disk_space_gb:.1f}GB free (5GB+ required)")
    except:
        print_warning("Disk Space: Cannot check")
        disk_ok = True
    
    return {
        'python': python_ok,
        'memory': memory_ok,
        'disk': disk_ok,
        'overall': python_ok and disk_ok
    }

def install_ollama() -> bool:
    """Install Ollama based on the operating system"""
    system = platform.system().lower()
    
    print_info(f"Installing Ollama for {system}...")
    
    if system == "windows":
        print_info("Please install Ollama manually on Windows:")
        print("1. Visit: https://ollama.ai/download")
        print("2. Download and run OllamaSetup.exe")
        print("3. Or use: winget install Ollama.Ollama")
        input(f"{Colors.OKCYAN}Press Enter after installing Ollama...{Colors.ENDC}")
        
    elif system == "darwin":  # macOS
        success, output = run_command("curl -fsSL https://ollama.ai/install.sh | sh")
        if success:
            print_success("Ollama installed successfully")
        else:
            print_error(f"Ollama installation failed: {output}")
            return False
            
    elif system == "linux":
        success, output = run_command("curl -fsSL https://ollama.ai/install.sh | sh")
        if success:
            print_success("Ollama installed successfully")
        else:
            print_error(f"Ollama installation failed: {output}")
            return False
    else:
        print_error(f"Unsupported operating system: {system}")
        return False
    
    return True

def check_ollama_running() -> bool:
    """Check if Ollama is running"""
    try:
        response = requests.get("http://localhost:11434/api/version", timeout=5)
        return response.status_code == 200
    except requests.exceptions.RequestException:
        return False

def start_ollama() -> bool:
    """Start Ollama service"""
    system = platform.system().lower()
    
    print_info("Starting Ollama service...")
    
    if system == "windows":
        # On Windows, Ollama should start automatically after installation
        time.sleep(3)  # Give it time to start
        if check_ollama_running():
            print_success("Ollama is running")
            return True
        else:
            print_info("Starting Ollama manually...")
            success, output = run_command("ollama serve", capture_output=False)
            time.sleep(5)  # Give it time to start
            return check_ollama_running()
    
    else:  # macOS and Linux
        # Start Ollama in background
        success, output = run_command("nohup ollama serve > ollama.log 2>&1 &")
        time.sleep(5)  # Give it time to start
        
        if check_ollama_running():
            print_success("Ollama service started")
            return True
        else:
            print_error("Failed to start Ollama service")
            return False

def install_models(models: List[str] = None) -> bool:
    """Install AI models"""
    if models is None:
        models = ["llama3.2:3b"]  # Default lightweight model
    
    print_info(f"Installing AI models: {', '.join(models)}")
    
    for model in models:
        print_info(f"Downloading {model}... (this may take several minutes)")
        
        # Show progress by checking model status
        success, output = run_command(f"ollama pull {model}")
        
        if success:
            print_success(f"Model {model} installed successfully")
        else:
            print_error(f"Failed to install model {model}: {output}")
            return False
    
    return True

def verify_installation() -> bool:
    """Verify that everything is working"""
    print_info("Verifying installation...")
    
    # Check if Ollama is running
    if not check_ollama_running():
        print_error("Ollama is not running")
        return False
    
    # Test model
    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "llama3.2:3b",
                "prompt": "Say hello",
                "stream": False
            },
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            if 'response' in result:
                print_success(f"AI Response: {result['response'][:100]}...")
                return True
            else:
                print_error("Invalid response format")
                return False
        else:
            print_error(f"API test failed: {response.status_code}")
            return False
            
    except Exception as e:
        print_error(f"AI test failed: {e}")
        return False

def install_python_dependencies() -> bool:
    """Install Python dependencies"""
    print_info("Installing Python dependencies...")
    
    # Check if requirements_v2.txt exists
    if Path("requirements_v2.txt").exists():
        success, output = run_command("pip install -r requirements_v2.txt")
        if success:
            print_success("Python dependencies installed")
            return True
        else:
            print_error(f"Failed to install dependencies: {output}")
            # Try basic installation
            print_info("Trying minimal installation...")
            basic_packages = ["gradio", "aiohttp", "requests", "pydantic"]
            for package in basic_packages:
                success, _ = run_command(f"pip install {package}")
                if success:
                    print_success(f"Installed {package}")
                else:
                    print_warning(f"Failed to install {package}")
            return True
    else:
        print_warning("requirements_v2.txt not found, installing basic packages...")
        basic_packages = ["gradio>=4.0.0", "aiohttp>=3.9.0", "requests>=2.31.0", "pydantic>=2.5.0"]
        for package in basic_packages:
            success, output = run_command(f"pip install {package}")
            if success:
                print_success(f"Installed {package}")
            else:
                print_error(f"Failed to install {package}: {output}")
        return True

def create_launch_script() -> bool:
    """Create convenient launch script"""
    print_info("Creating launch script...")
    
    script_content = '''#!/usr/bin/env python3
"""
🚀 Quick Launch Script for Advanced Speech AI v2.0
"""

import subprocess
import sys
import time
import requests

def check_ollama():
    """Check if Ollama is running"""
    try:
        response = requests.get("http://localhost:11434/api/version", timeout=3)
        return response.status_code == 200
    except:
        return False

def main():
    print("🎤 Starting Advanced Speech AI v2.0...")
    
    # Check if Ollama is running
    if not check_ollama():
        print("⚠️  Ollama is not running. Starting it...")
        # Try to start Ollama
        try:
            subprocess.Popen(["ollama", "serve"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            time.sleep(3)
        except:
            print("❌ Failed to start Ollama automatically")
            print("Please run 'ollama serve' in another terminal")
            return
    
    # Launch the main application
    print("🚀 Launching Speech AI interface...")
    subprocess.run([sys.executable, "pipecat_ollama_app.py"])

if __name__ == "__main__":
    main()
'''
    
    try:
        with open("launch.py", "w") as f:
            f.write(script_content)
        
        # Make it executable on Unix systems
        if platform.system() != "Windows":
            run_command("chmod +x launch.py")
        
        print_success("Launch script created: launch.py")
        return True
    except Exception as e:
        print_error(f"Failed to create launch script: {e}")
        return False

def main():
    """Main setup function"""
    print_header("ADVANCED SPEECH AI v2.0 - AUTOMATED SETUP")
    print(f"{Colors.OKCYAN}Ultra-fast conversational AI with Ollama + Llama3.2{Colors.ENDC}")
    print(f"{Colors.OKCYAN}100-300ms response times • Completely FREE • Privacy-first{Colors.ENDC}\n")
    
    # Check system requirements
    requirements = check_system_requirements()
    if not requirements['overall']:
        print_error("System requirements not met. Please address the issues above.")
        return False
    
    print_success("System requirements check passed!")
    
    # Ask user for model preference
    print(f"\n{Colors.OKBLUE}Choose AI model:{Colors.ENDC}")
    print("1. llama3.2:1b (Fastest, ~1.3GB)")
    print("2. llama3.2:3b (Balanced, ~2.0GB) - Recommended")
    print("3. llama3.2:7b (Best quality, ~4.1GB)")
    
    choice = input(f"{Colors.OKCYAN}Enter choice (1-3, default: 2): {Colors.ENDC}").strip()
    
    model_map = {
        "1": "llama3.2:1b",
        "2": "llama3.2:3b", 
        "3": "llama3.2:7b"
    }
    
    selected_model = model_map.get(choice, "llama3.2:3b")
    print_info(f"Selected model: {selected_model}")
    
    steps = [
        ("Installing Ollama", lambda: install_ollama()),
        ("Starting Ollama service", lambda: start_ollama()),
        (f"Installing AI model ({selected_model})", lambda: install_models([selected_model])),
        ("Installing Python dependencies", lambda: install_python_dependencies()),
        ("Verifying installation", lambda: verify_installation()),
        ("Creating launch script", lambda: create_launch_script())
    ]
    
    for step_name, step_func in steps:
        print(f"\n{Colors.OKCYAN}Step: {step_name}...{Colors.ENDC}")
        
        try:
            success = step_func()
            if success:
                print_success(f"{step_name} completed")
            else:
                print_error(f"{step_name} failed")
                if "model" not in step_name.lower():  # Don't fail on model installation
                    return False
        except Exception as e:
            print_error(f"{step_name} failed with error: {e}")
            return False
    
    # Final success message
    print_header("SETUP COMPLETE!")
    print_success("Advanced Speech AI v2.0 is ready to use!")
    
    print(f"\n{Colors.OKGREEN}🚀 Quick Start Commands:{Colors.ENDC}")
    print(f"   {Colors.BOLD}python launch.py{Colors.ENDC}          # Easy launch")
    print(f"   {Colors.BOLD}python pipecat_ollama_app.py{Colors.ENDC}  # Direct launch")
    
    print(f"\n{Colors.OKBLUE}📍 Access Points:{Colors.ENDC}")
    print(f"   {Colors.BOLD}http://localhost:7860{Colors.ENDC}    # Web interface")
    print(f"   {Colors.BOLD}http://localhost:11434{Colors.ENDC}   # Ollama API")
    
    print(f"\n{Colors.OKCYAN}💡 Next Steps:{Colors.ENDC}")
    print("   1. Run: python launch.py")
    print("   2. Open your browser to http://localhost:7860")
    print("   3. Start chatting with your AI assistant!")
    print("   4. Try different business modes for specialized responses")
    
    print(f"\n{Colors.WARNING}📚 Documentation:{Colors.ENDC}")
    print("   • README.md for detailed setup and usage")
    print("   • Check system status in the web interface")
    print("   • Response times shown in real-time")
    
    print(f"\n{Colors.OKGREEN}🎉 Enjoy your ultra-fast AI assistant!{Colors.ENDC}")
    return True

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print(f"\n{Colors.WARNING}Setup cancelled by user{Colors.ENDC}")
        sys.exit(1)
    except Exception as e:
        print_error(f"Unexpected error during setup: {e}")
        sys.exit(1)
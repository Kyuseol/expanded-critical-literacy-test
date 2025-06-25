import os
import sys
import requests
import subprocess
import time
import platform

def check_server_status(url="http://localhost:8000"):
    """Check if the backend server is running and accessible."""
    try:
        response = requests.get(f"{url}/docs", timeout=2)
        if response.status_code == 200:
            print(f"✅ Backend server is running at {url}")
            return True
    except requests.exceptions.ConnectionError:
        print(f"❌ Backend server is not running at {url}")
    except Exception as e:
        print(f"❌ Error checking server status: {e}")
    return False

def start_server():
    """Start the FastAPI backend server."""
    python_cmd = "python" if platform.system() == "Windows" else "python3"
    try:
        # Change to the backend directory if needed
        server_process = subprocess.Popen(
            f"{python_cmd} -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000",
            shell=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        print("🚀 Starting backend server...")
        time.sleep(3)  # Give server time to start
        
        # Check if server started successfully
        if check_server_status():
            print("Server started successfully!")
            return True
        else:
            print("Failed to start server. Check output below:")
            for i in range(10):  # Try to capture startup errors
                if server_process.stderr.readable():
                    error = server_process.stderr.readline()
                    if error:
                        print(f"Error: {error}")
                time.sleep(0.5)
            return False
    except Exception as e:
        print(f"Failed to start server: {e}")
        return False

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "start":
        start_server()
    else:
        if not check_server_status():
            print("\nTo start the server, run: python check_server.py start") 
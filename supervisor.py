import subprocess
import sys
import time

PYTHON_EXECUTABLE = sys.executable
APP_FILE = "app.py"

while True:
    print("Starting service...")
    process = subprocess.Popen([PYTHON_EXECUTABLE, APP_FILE])
    process.wait()
    print("Service stopped. Restarting in 3 seconds...")
    time.sleep(3)
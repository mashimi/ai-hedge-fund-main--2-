
import sys
import os
import subprocess

def run_hedge_fund():
    print("Starting Hedge Fund Simulation...", flush=True)
    # We will use subprocess to call the main script to ensure we capture output
    # pointing to the python executable in the current environment
    cmd = [sys.executable, "src/main.py", "--ticker", "AAPL,nvda", "--show-reasoning"]
    
    process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, cwd=os.getcwd())
    
    print("Process started. Pid:", process.pid, flush=True)
    
    for line in process.stdout:
        print(line, end='', flush=True)
        
    process.wait()
    print("Finished with exit code:", process.returncode, flush=True)

if __name__ == "__main__":
    run_hedge_fund()

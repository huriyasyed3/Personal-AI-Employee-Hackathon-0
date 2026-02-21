import time
import subprocess
from pathlib import Path

VAULT_PATH = Path(__file__).parent

print("Auto-Trigger started... checking every 5 minutes (safe mode)")

while True:
    try:
        print("Checking Needs_Action...")
        result = subprocess.run(
            ["uv", "run", "trigger_claude.py"],
            cwd=str(VAULT_PATH),
            capture_output=True,
            text=True
        )
        print("Trigger output:\n", result.stdout.strip())
        if result.stderr:
            print("Trigger error:\n", result.stderr.strip())
    except Exception as e:
        print("Orchestrator error:", str(e))

    time.sleep(300)  # 5 minutes – safe for battery
    
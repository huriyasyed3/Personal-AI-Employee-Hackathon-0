from pathlib import Path
import time

VAULT_PATH = Path(__file__).parent
APPROVED = VAULT_PATH / "Approved"

print("Approval Watcher started... monitoring Approved folder")

seen_files = set()

while True:
    for file in APPROVED.glob("*.md"):
        if file.name not in seen_files:
            print(f"New approval detected! File: {file.name}")
            print("Future: Trigger real action (email send, etc.)")
            # Abhi sirf log karo
            seen_files.add(file.name)
    time.sleep(60)  # 1 min check
import time
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

VAULT_PATH = Path(__file__).parent  # automatically vault root
NEEDS_ACTION = VAULT_PATH / "Needs_Action"

class DropHandler(FileSystemEventHandler):
    def on_created(self, event):
        if event.is_directory:
            return
        source = Path(event.src_path)
        print(f"New file detected: {source.name}")
        
        # Simple action: copy to Needs_Action with .md metadata
        dest = NEEDS_ACTION / f"FILE_{source.name}.md"
        dest.write_text(f"""---
type: file_drop
original_name: {source.name}
detected_at: {time.strftime("%Y-%m-%d %H:%M:%S")}
---
New file dropped for processing: {source.name}
Please review and take action.
""")
        print(f"Created task file: {dest}")

if __name__ == "__main__":
    print("Starting File System Watcher...")
    print(f"Watching vault: {VAULT_PATH}")
    print(f"Will create tasks in: {NEEDS_ACTION}")
    
    event_handler = DropHandler()
    observer = Observer()
    observer.schedule(event_handler, str(VAULT_PATH), recursive=False)
    observer.start()
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()
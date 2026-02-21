from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from google_auth_oauthlib.flow import InstalledAppFlow
from pathlib import Path
import time

VAULT_PATH = Path(__file__).parent
NEEDS_ACTION = VAULT_PATH / 'Needs_Action'
SCOPES = ['https://mail.google.com/']  # Full access (read + modify)

TOKEN_PATH = VAULT_PATH / 'token.json'
CREDENTIALS_PATH = VAULT_PATH / 'credentials.json'

creds = None
if TOKEN_PATH.exists():
    creds = Credentials.from_authorized_user_file(str(TOKEN_PATH), SCOPES)

if not creds or not creds.valid:
    if creds and creds.expired and creds.refresh_token:
        from google.auth.transport.requests import Request
        request = Request()
        creds.refresh(request)
    else:
        flow = InstalledAppFlow.from_client_secrets_file(str(CREDENTIALS_PATH), SCOPES)
        creds = flow.run_local_server(port=0)
    TOKEN_PATH.write_text(creds.to_json())
service = build('gmail', 'v1', credentials=creds)

print("Gmail Watcher started... checking unread important emails every 2 minutes")

processed_ids = set()

while True:
    try:
        results = service.users().messages().list(userId='me', q='is:unread is:important').execute()
        messages = results.get('messages', [])
        for msg in messages:
            msg_id = msg['id']
            if msg_id in processed_ids:
                continue
            md_path = NEEDS_ACTION / f"EMAIL_{msg_id}.md"
            md_path.write_text(f"""---
type: email
id: {msg_id}
priority: high
received: {time.strftime("%Y-%m-%d %H:%M:%S")}
---
New unread important email detected in Gmail.
ID: {msg_id}
Check your inbox for details.
Suggested actions: Reply, archive, forward.
""")
            print(f"Created email task: {md_path}")
            processed_ids.add(msg_id)
    except Exception as e:
        print("Gmail Watcher error:", str(e))
        time.sleep(60)  # error pe thoda wait

    time.sleep(120)  # 2 minutes
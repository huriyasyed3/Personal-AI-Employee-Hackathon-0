# import subprocess
# from pathlib import Path

# # ------------------------
# # FOLDER SETUP
# # ------------------------
# VAULT_PATH = Path(__file__).parent
# NEEDS_ACTION = VAULT_PATH / "Needs_Action"
# PLANS_DIR = VAULT_PATH / "Plans"

# # ------------------------
# # HELPER FUNCTIONS
# # ------------------------
# def get_md_files():
#     # Only markdown files
#     return [f for f in NEEDS_ACTION.glob("*.md")]

# # ------------------------
# # MAIN TRIGGER FUNCTION
# # ------------------------
# def trigger_claude():
#     files = get_md_files()
#     if not files:
#         print("No pending actions.")
#         return

#     print(f"Found {len(files)} pending actions. Triggering Claude...")

#     # Filenames to send in prompt
#     filenames = "\n".join([f.name for f in files])

#     # Prompt to Claude
#     prompt = f"""
# You are an AI assistant.

# You will create plans for the following markdown files ONLY:
# {filenames}

# For EACH file, respond in EXACTLY this format:

# ===PLAN_START===
# FILENAME: Plan_<original_filename>.md
# OBJECTIVE:
# (short objective)

# STEPS:
# - [ ] step 1
# - [ ] step 2

# APPROVAL_NEEDED: Yes or No
# ===PLAN_END===

# Respond ONLY in this format.
# """

#     # Run Claude via ccr
#     result = subprocess.run(
#         "ccr code",
#         cwd=str(VAULT_PATH),
#         shell=True,
#         input=prompt,
#         stdout=subprocess.PIPE,
#         stderr=subprocess.PIPE,
#         text=True,
#         timeout=300  # 5 minutes max
#     )

#     output = result.stdout.strip()
#     print("Claude raw output:\n", output)

#     if not output:
#         print("❌ Claude returned nothing")
#         return

#     # Make Plans folder if missing
#     PLANS_DIR.mkdir(exist_ok=True)

#     # Split output into individual plans
#     blocks = output.split("===PLAN_START===")
#     created_count = 0

#     for block in blocks:
#         if "===PLAN_END===" not in block:
#             continue

#         content = block.split("===PLAN_END===")[0].strip()
#         lines = content.splitlines()

#         if not lines or not lines[0].startswith("FILENAME:"):
#             continue

#         # Fix filename double .md
#         raw_name = lines[0].replace("FILENAME:", "").strip()
#         filename = raw_name.replace(".md.md", ".md")

#         # Trim extra newlines from plan text
#         plan_text = "\n".join(lines[1:]).strip()

#         plan_path = PLANS_DIR / filename
#         plan_path.write_text(plan_text, encoding="utf-8")

#         print(f" Created {plan_path.name}")
#         created_count += 1

#     print(f"\n Total plans created: {created_count}")

# # ------------------------
# # RUN SCRIPT
# # ------------------------
# if __name__ == "__main__":
#     trigger_claude()



import subprocess
from pathlib import Path
import time

# ------------------------
# FOLDER SETUP
# ------------------------
VAULT_PATH = Path(__file__).parent
NEEDS_ACTION = VAULT_PATH / "Needs_Action"
PLANS_DIR = VAULT_PATH / "Plans"
PENDING_APPROVAL = VAULT_PATH / "Pending_Approval"

# ------------------------
# HELPER FUNCTIONS
# ------------------------
def get_md_files():
    # Only markdown files
    return [f for f in NEEDS_ACTION.glob("*.md")]

# ------------------------
# MAIN TRIGGER FUNCTION
# ------------------------
def trigger_claude():
    files = get_md_files()
    if not files:
        print("No pending actions.")
        return

    print(f"Found {len(files)} pending actions. Triggering Claude...")

    # Filenames to send in prompt
    filenames = "\n".join([f.name for f in files])

    # Prompt to Claude
    prompt = f"""
You are an AI assistant.

You will create plans for the following markdown files ONLY:
{filenames}

For EACH file, respond in EXACTLY this format:

===PLAN_START===
FILENAME: Plan_<original_filename>.md
OBJECTIVE:
(short objective)

STEPS:
- [ ] step 1
- [ ] step 2

APPROVAL_NEEDED: Yes or No
===PLAN_END===

Respond ONLY in this format.
"""

    # Run Claude via ccr
    result = subprocess.run(
        "ccr code",
        cwd=str(VAULT_PATH),
        shell=True,
        input=prompt,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        timeout=300  # 5 minutes max
    )

    output = result.stdout.strip()
    print("Claude raw output:\n", output)

    if not output:
        print("❌ Claude returned nothing")
        return

    # Make Plans folder if missing
    PLANS_DIR.mkdir(exist_ok=True)

    # Split output into individual plans
    blocks = output.split("===PLAN_START===")
    created_count = 0

    for block in blocks:
        if "===PLAN_END===" not in block:
            continue

        content = block.split("===PLAN_END===")[0].strip()
        lines = content.splitlines()

        if not lines or not lines[0].startswith("FILENAME:"):
            continue

        # Fix filename double .md
        raw_name = lines[0].replace("FILENAME:", "").strip()
        filename = raw_name.replace(".md.md", ".md")

        # Trim extra newlines from plan text
        plan_text = "\n".join(lines[1:]).strip()

        plan_path = PLANS_DIR / filename
        plan_path.write_text(plan_text, encoding="utf-8")

        print(f"Created {plan_path.name}")
        created_count += 1

        # ----------------- APPROVAL LOGIC -----------------
        # Check if Claude said approval is needed
        if "APPROVAL_NEEDED: Yes" in plan_text:
            # Create Pending_Approval folder if not exists
            PENDING_APPROVAL.mkdir(exist_ok=True)
            
            # Unique approval file name with timestamp
            approval_filename = f"APPROVAL_{filename.replace('.md', '')}_{time.strftime('%Y%m%d_%H%M%S')}.md"
            approval_path = PENDING_APPROVAL / approval_filename
            
            approval_path.write_text(f"""---
type: approval_request
plan_file: {filename}
reason: Plan requires human review (as per Claude)
created: {time.strftime("%Y-%m-%d %H:%M:%S")}
status: pending
---
Review the plan: Plans/{filename}

To approve: Move this file to ../Approved/
To reject: Move to ../Rejected/

Once moved, the system can proceed with next steps (future MCP integration).
""")
            print(f"Approval request created: {approval_path}")

    print(f"\nTotal plans created: {created_count}")

# ------------------------
# RUN SCRIPT
# ------------------------
if __name__ == "__main__":
    trigger_claude()
import os
import sys
import json
import requests
from google import genai

# 1. Load Environment Variables
gemini_key = os.getenv("GEMINI_API_KEY")
jira_url = os.getenv("JIRA_BASE_URL")
jira_email = os.getenv("JIRA_USER_EMAIL")
jira_token = os.getenv("JIRA_API_TOKEN")
project_key = os.getenv("JIRA_PROJECT_KEY")
file_path = os.getenv("SPEC_FILE_PATH")

if not file_path:
    print("Error: SPEC_FILE_PATH is missing.")
    sys.exit(1)

# 2. Read the Markdown File
with open(file_path, "r", encoding="utf-8") as f:
    spec_content = f.read()

# 3. Configure the New Google GenAI Client
client = genai.Client(api_key=gemini_key)

prompt = f"""
You are an expert Technical Product Manager. I will provide you with a specification document.
Your task is to break this document down into actionable Jira tickets.

Requirements:
1. Create 1 Epic for the overall feature.
2. Create several User Stories under this Epic.
3. Create Tasks for technical work (like database changes or API endpoints) under the relevant Stories.
4. Return ONLY a valid JSON array of objects. Do not include markdown formatting like ```json.

Format each object like this:
{{
    "type": "Epic" | "Story" | "Task",
    "summary": "Short title",
    "description": "Detailed description with acceptance criteria if applicable",
    "parent_summary": "If this is a Story, the summary of the Epic. If this is a Task, the summary of the Story. Null if Epic."
}}

Document to parse:
{spec_content}
"""

print("Asking Gemini to parse the document...")
# Using the newest model
response = client.models.generate_content(
    model='gemini-2.0-flash',
    contents=prompt,
)
response_text = response.text.strip()

# Clean up potential markdown formatting from AI response
if response_text.startswith("```json"):
    response_text = response_text[7:-3]
elif response_text.startswith("```"):
    response_text = response_text[3:-3]

try:
    tickets = json.loads(response_text)
except json.JSONDecodeError:
    print("Failed to parse JSON from AI.")
    print(response_text)
    sys.exit(1)

print(f"AI generated {len(tickets)} tickets.")

# 4. Create Tickets in Jira
auth = (jira_email, jira_token)
headers = {
    "Accept": "application/json",
    "Content-Type": "application/json"
}

created_issues = {} # Map summary to issue key so we can link parents

# Sort so Epics are created first, then Stories, then Tasks
tickets.sort(key=lambda x: {"Epic": 0, "Story": 1, "Task": 2}.get(x.get("type", "Task"), 3))

for ticket in tickets:
    issue_type = ticket.get("type", "Task")
    
    payload = {
        "fields": {
            "project": {"key": project_key},
            "summary": ticket["summary"],
            "description": {
                "type": "doc",
                "version": 1,
                "content": [
                    {
                        "type": "paragraph",
                        "content": [{"type": "text", "text": ticket.get("description", "")}]
                    }
                ]
            },
            "issuetype": {"name": issue_type}
        }
    }

    # Handle Parent linking
    parent_summary = ticket.get("parent_summary")
    if parent_summary and parent_summary in created_issues:
        parent_key = created_issues[parent_summary]
        payload["fields"]["parent"] = {"key": parent_key}

    # Make the API call
    response = requests.post(
        f"{jira_url}/rest/api/3/issue",
        headers=headers,
        auth=auth,
        json=payload
    )

    if response.status_code == 201:
        issue_key = response.json()["key"]
        created_issues[ticket["summary"]] = issue_key
        print(f"✅ Created {issue_type}: {issue_key} - {ticket['summary']}")
    else:
        print(f"❌ Failed to create {ticket['summary']}: {response.text}")
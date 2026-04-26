'''
***export_ditto_projects_to_translation.py***

This program reads in the Ditto projects manifest from projects.yaml and exports
all strings in REVIEW or FINAL contained in those projects to a .json as follows:

./ditto/{project_name}/{project_name}.json

'''

import os
import json
import requests
import re
import yaml
from dotenv import load_dotenv

# -------------------------------------------------
# Helpers
# -------------------------------------------------

def sanitize_for_windows(name: str, replacement: str = "_") -> str:
    """
    Remove characters Windows does not allow in filenames or folders.
    """
    illegal = r'[<>:"/\\|?*\x00-\x1F]'
    name = re.sub(illegal, replacement, name)
    name = name.rstrip(" .")
    return name or "untitled"


def transform_input(data):
    """
    Transform Ditto API output into keyed dictionary:
    {
        "<id>": {
            "value": "<text>",
            "_description": "<notes>"
        }
    }
    """
    output = {}
    for item in data:
        key = item["id"]
        output[key] = {
            "value": item.get("text"),
            "_description": item.get("notes")
        }
    return output


# -------------------------------------------------
# Configuration
# -------------------------------------------------

load_dotenv()

API_URL = "https://api.dittowords.com/v2/textItems"
API_KEY = os.getenv("DITTO_WORDS_API")

if not API_KEY:
    raise RuntimeError("DITTO_WORDS_API is not set in the .env file")

HEADERS = {
    "Authorization": API_KEY
}

PROJECTS_FILE = "projects.yaml"

# Base directory: E:\cnhos_translations
BASE_DIR = os.getcwd()

# Output directory: E:\cnhos_translations\ditto
OUTPUT_ROOT = os.path.join(BASE_DIR, "ditto")
os.makedirs(OUTPUT_ROOT, exist_ok=True)


# -------------------------------------------------
# Load projects from YAML
# -------------------------------------------------

with open(PROJECTS_FILE, "r", encoding="utf-8") as f:
    data = yaml.safe_load(f)

projects = data.get("projects", [])

if not isinstance(projects, list):
    raise ValueError("projects.yaml must contain a 'projects' list")


# -------------------------------------------------
# Process each project
# -------------------------------------------------

for project in projects:
    project_id = project.get("id")

    if not project_id:
        print("⚠️  Skipping project with missing 'id'")
        continue

    print(f"▶ Processing project: {project_id}")

    safe_project_id = sanitize_for_windows(project_id)

    # Create project directory: ditto/<project_id>/
    project_dir = os.path.join(OUTPUT_ROOT, safe_project_id)
    os.makedirs(project_dir, exist_ok=True)

    filter_query = json.dumps({
        "projects": [{"id": project_id}]
    })

    try:
        response = requests.get(
            API_URL,
            headers=HEADERS,
            params={"filter": filter_query},
            timeout=60
        )
        response.raise_for_status()
    except requests.RequestException as e:
        print(f"❌ API error for project '{project_id}': {e}")
        continue

    items = response.json()
    
    # Keep ONLY FINAL + REVIEW, excluding NONTRANSLATABLE items
    filtered_items = [
        item for item in items
        if item.get("status") in ("FINAL", "REVIEW")
        and "NONTRANSLATABLE" not in (item.get("tags") or [])
    ]

    # ✅ APPLY TRANSFORMATION HERE
    transformed_output = transform_input(filtered_items)

    # Write transformed JSON
    output_file = os.path.join(
        project_dir,
        f"{safe_project_id}.json"
    )

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(transformed_output, f, indent=4, ensure_ascii=False)

    print(f"✅ Saved {len(transformed_output)} entries → {output_file}")

print("\n🎉 All projects processed successfully.")

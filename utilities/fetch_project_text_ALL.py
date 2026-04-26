import sys
import os
import json
import requests
from dotenv import load_dotenv

if len(sys.argv) < 3:
    print("Usage: python fetch_project_text_ALL.py <filename>")
    sys.exit(1)

filename = sys.argv[1]
outname = sys.argv[2]

load_dotenv()

url = "https://api.dittowords.com/v2/textItems"
project_id="dump"

headers = {"Authorization": os.getenv("DITTO_WORDS_API")}

with open(filename, "r", encoding="utf-8") as f:
    projects = json.load(f)
    print(projects)
    querystring=json.dumps({"projects": projects})

response = requests.get(url, headers=headers, params={"filter": querystring})

"""with open("".join([project_id, "_ALL.json"]), "w", encoding="utf-8") as fhand:
    json.dump(response.json(), fhand, indent=4, ensure_ascii=False)"""

## debug strings
#print(response.status_code)
#print(response.text[:500])

with open(outname, "w", encoding="utf-8") as fhand:
    json.dump(response.json(), fhand, indent=4, ensure_ascii=False)
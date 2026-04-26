import os
import json
import requests
from dotenv import load_dotenv

load_dotenv()
url = "https://api.dittowords.com/v2/projects"

headers = {"Authorization": os.getenv("DITTO_WORDS_API")}

response = requests.get(url, headers=headers)

print(json.dumps(response.json(), indent=4))

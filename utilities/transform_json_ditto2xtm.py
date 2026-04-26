'''
***transform_json_ditto2xtm.py***

This script transforms the Ditto API output in json form to the simplified json form 
ingested by XTM containing only segment ID, text, and comment

'''

import json
import sys


def transform_input(data):
    output = {}
    for item in data:
        key = item["id"]
        output[key] = {
            "value": item["text"],
            "_description": item["notes"]
        }
    return output

def main():
    if len(sys.argv) != 3:
        print("Usage: python transform_json.py <input_file> <output_file>")
        sys.exit(1)

    input_file = sys.argv[1]
    output_file = sys.argv[2]

    try:
        with open(input_file, 'r', encoding="utf-8") as f:
            input_data = json.load(f)

        transformed = transform_input(input_data)

        with open(output_file, 'w', encoding="utf-8") as f:
            json.dump(transformed, f, indent=4, ensure_ascii=False)

        print(f"Transformation complete. Output saved to '{output_file}'.")

    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()

"""
Localization Format Converter (Qt Plural Logic)
==============================================
Converts a source JSON into language-specific JSON files.
Logic:
- Identifies a "plural trigger" if text contains '{numerus}' and the 
  ID does NOT already end in '_one' or '_other'.
- Polish (pl_PL): Generates 'one', 'few', 'many'.
- Others (en, de, fr): Generates 'one', 'other'.
"""

import json
import argparse
import os

# Define plural forms per locale to match Qt's specific requirements
LOCALE_CONFIG = {
    "de_DE": ["one", "other"],
    "fr_FR": ["one", "other"],
    "pl_PL": ["one", "few", "many"]
}

def convert_to_translatable(source_json_path):
    if not os.path.exists(source_json_path):
        print(f"Error: File {source_json_path} not found.")
        return

    try:
        with open(source_json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except Exception as e:
        print(f"Error reading JSON: {e}")
        return

    output_files = {locale: {} for locale in LOCALE_CONFIG}

    for item in data:
        base_id = item.get("id", "")
        text = item.get("text", "")
        notes = item.get("notes", "")
        
        if not base_id or text is None:
            continue

        # Logic: Is it a plural trigger?
        # 1. Contains '{numerus}' in text
        # 2. ID does not already end in '_one' or '_other'
        is_trigger = (
            "{numerus}" in text and 
            not base_id.endswith(("_one", "_other"))
        )

        is_english_plural = (
            "{numerus}" in text and 
            base_id.endswith(("_one", "_other"))
        )

        for locale, plural_forms in LOCALE_CONFIG.items():
            if is_trigger:
                # Expand into locale-specific forms
                for form in plural_forms:
                    plural_id = f"{base_id}_{form}"
                    output_files[locale][plural_id] = {
                        "value": text,
                        "_description": notes
                    }
            else:
                # Standard entry or already a specific variant
                if not is_english_plural:
                    output_files[locale][base_id] = {
                        "value": text,
                        "_description": notes
                    }

    # Save the files
    for locale, content in output_files.items():
        file_name = f"./plurals/{locale}.json"
        with open(file_name, 'w', encoding='utf-8') as out_f:
            json.dump(content, out_f, indent=4, ensure_ascii=False)
        print(f"Generated: {file_name}")

def main():
    parser = argparse.ArgumentParser(description="Convert source JSON to locale-specific translatable formats.")
    parser.add_argument("--json", required=True, help="Path to the source JSON file")
    args = parser.parse_args()

    convert_to_translatable(args.json)

if __name__ == "__main__":
    main()
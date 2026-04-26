"""
TS File Localization Updater
============================

This script synchronizes localization data from a JSON source into a Qt Linguist (.ts) 
XML file. It operates based on the following logic:

1. ID Matching: 
   Iterates through each <message> in the .ts file. If the ID exists in the JSON, 
   it updates the source text and the extra comment (notes).

2. Source & Comment Update: 
   - Updates <source> with the JSON 'text', replacing '{numerus}' with '%n'.
   - Updates <extracomment> with the JSON 'notes' field.

3. Pluralization (Numerus): 
   - If suffixes like '_one', '_few', or '_many' are found in the JSON for a base ID, 
     it generates the corresponding <numerusform> tags.
   - Removes 'type="unfinished"' from the <translation> tag.

Usage:
    python sync_translations.py --json data.json --ts file.ts
"""

import json
import os
import argparse
from lxml import etree

def update_ts_from_json(json_file_path, ts_file_path):
    if not os.path.exists(json_file_path) or not os.path.exists(ts_file_path):
        print("Error: Check file paths.")
        return

    # 1. Load JSON data
    try:
        with open(json_file_path, 'r', encoding='utf-8') as f:
            json_data = json.load(f)
    except Exception as e:
        print(f"Error reading JSON: {e}")
        return

    # Create maps for text and notes
    # We replace {numerus} here so it's ready for the .ts format
    text_map = {item['id']: item['text'].replace('{numerus}', '%n') for item in json_data if 'id' in item}
    notes_map = {item['id']: item.get('notes', '') for item in json_data if 'id' in item}

    # 2. Parse the .ts file
    try:
        parser = etree.XMLParser(remove_blank_text=False)
        tree = etree.parse(ts_file_path, parser)
    except Exception as e:
        print(f"Error parsing TS file: {e}")
        return

    root = tree.getroot()
    updated_count = 0

    # 3. Iterate over IDs found in the .ts file
    for message in root.xpath("//message"):
        ts_id = message.get("id")
        
        if ts_id in text_map:
            updated_count += 1
            
            # Update <source>
            source = message.find("source")
            if source is not None:
                source.text = text_map[ts_id]

            # Update <extracomment> with "notes" from JSON
            extracomment = message.find("extracomment")
            if extracomment is None:
                # If it doesn't exist, create it before the translation tag
                extracomment = etree.Element("extracomment")
                message.insert(message.index(message.find("translation")), extracomment)
            extracomment.text = notes_map[ts_id]

            # Update <translation>
            translation = message.find("translation")
            if translation is not None:
                translation.attrib.pop("type", None) # Remove "unfinished"
                
                # Check for plural variants in JSON
                plural_variants = ["one", "other", "few", "many"]
                found_variants = [f"{ts_id}_{v}" for v in plural_variants if f"{ts_id}_{v}" in text_map]

                if found_variants:
                    # Clear existing content for plurals
                    translation.text = None
                    for child in list(translation):
                        translation.remove(child)
                    
                    # Logic to maintain specific order for Qt: one -> few -> many -> other
                    # We iterate through the standard plural order
                    for v in plural_variants:
                        variant_id = f"{ts_id}_{v}"
                        if variant_id in text_map:
                            n_form = etree.SubElement(translation, "numerusform")
                            n_form.text = text_map[variant_id]
                else:
                    # If it's a standard string like "Back", update the translation text directly
                    # (Unless it's already structured as a plural message)
                    if message.get("numerus") != "yes":
                        translation.text = text_map[ts_id]

    # 4. Write changes
    tree.write(ts_file_path, encoding="utf-8", xml_declaration=True, pretty_print=True)
    print(f"Successfully updated {updated_count} entries in '{ts_file_path}'.")

def main():
    parser = argparse.ArgumentParser(description="Update a .ts file with data from a .json file.")
    parser.add_argument("--json", required=True, help="Path to the source JSON file")
    parser.add_argument("--ts", required=True, help="Path to the target .ts file")
    args = parser.parse_args()
    update_ts_from_json(args.json, args.ts)

if __name__ == "__main__":
    main()
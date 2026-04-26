"""
Localized JSON to TS Sync Tool
==============================
Updates a .ts file using the nested localized JSON format.

Logic:
1. ID Mapping: Finds 'id' in .ts and looks for it (or its plural forms) in JSON.
2. Value Extraction: Map JSON['value'] to <translation> and JSON['_description'] to <extracomment>.
3. Plural Handling: Automatically detects if a base ID has suffixed versions 
   (_one, _other, _few, _many) and populates <numerusform> tags.
"""

import json
import os
import argparse
from lxml import etree

def update_ts_from_localized_json(json_file_path, ts_file_path):
    if not os.path.exists(json_file_path) or not os.path.exists(ts_file_path):
        print("Error: Ensure both JSON and TS file paths are correct.")
        return

    # 1. Load Localized JSON (Nested Format)
    try:
        with open(json_file_path, 'r', encoding='utf-8') as f:
            json_data = json.load(f)
    except Exception as e:
        print(f"Error reading JSON: {e}")
        return

    # 2. Parse the .ts file
    try:
        parser = etree.XMLParser(remove_blank_text=False)
        tree = etree.parse(ts_file_path, parser)
    except Exception as e:
        print(f"Error parsing TS file: {e}")
        return

    root = tree.getroot()
    updated_count = 0

    # 3. Iterate over <message> tags in the TS
    for message in root.xpath("//message"):
        ts_id = message.get("id")
        
        # Plural suffixes to check in the nested JSON keys
        suffixes = ["one", "few", "many", "other"]
        
        # Check if the base ID or any plural variant exists in the JSON
        has_base = ts_id in json_data
        found_variants = [f"{ts_id}_{s}" for s in suffixes if f"{ts_id}_{s}" in json_data]

        if has_base or found_variants:
            updated_count += 1
            
            # Update <extracomment> (Notes) 
            # Use the description from the base ID or the first variant found
            desc_source_key = ts_id if has_base else found_variants[0]
            description = json_data[desc_source_key].get("_description", "")
            
            extracomment = message.find("extracomment")
            if extracomment is None:
                extracomment = etree.Element("extracomment")
                message.insert(message.index(message.find("translation")), extracomment)
            extracomment.text = description

            # Update <translation>
            translation = message.find("translation")
            if translation is not None:
                translation.attrib.pop("type", None) # Remove "unfinished"
                
                if found_variants:
                    # Clear for <numerusform> injection
                    translation.text = None
                    for child in list(translation):
                        translation.remove(child)
                    
                    # Qt Order: one -> few -> many -> other
                    for s in suffixes:
                        variant_key = f"{ts_id}_{s}"
                        if variant_key in json_data:
                            val = json_data[variant_key]["value"].replace("{numerus}", "%n")
                            n_form = etree.SubElement(translation, "numerusform")
                            n_form.text = val
                else:
                    # Standard string (e.g., "back")
                    val = json_data[ts_id]["value"].replace("{numerus}", "%n")
                    translation.text = val

    # 4. Save Changes
    tree.write(ts_file_path, encoding="utf-8", xml_declaration=True, pretty_print=True)
    print(f"Done! Updated {updated_count} messages in {ts_file_path} using {json_file_path}")

def main():
    parser = argparse.ArgumentParser(description="Sync localized nested JSON to Qt TS file.")
    parser.add_argument("--json", required=True, help="Path to localized JSON (e.g. de_DE.json)")
    parser.add_argument("--ts", required=True, help="Path to target .ts file")
    
    args = parser.parse_args()
    update_ts_from_localized_json(args.json, args.ts)

if __name__ == "__main__":
    main()
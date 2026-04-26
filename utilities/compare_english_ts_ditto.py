#!/usr/bin/env python3
import xml.etree.ElementTree as ET
import json
import csv
import argparse
import sys
from pathlib import Path


def extract_messages_from_ts(ts_path):
    """Extract message IDs and source text from a Qt TS XML file."""
    tree = ET.parse(ts_path)
    root = tree.getroot()

    messages = []
    for message in root.findall(".//message"):
        msg_id = message.get("id")
        source_elem = message.find("source")
        source_text = source_elem.text if source_elem is not None else ""

        messages.append({
            "id": msg_id,
            "source": source_text
        })

    return messages


def load_json_entries(json_path):
    """Load list of JSON entries."""
    with open(json_path, "r", encoding="utf-8") as f:
        return json.load(f)

#Need literal newlines in order to match on .ts file content
def literal_newlines(value):
    if isinstance(value, str):
        return value.replace("\\", "\\\\").replace("\n", "\\n").replace("\r", "\\r")
    return value


def export_to_csv(results, csv_path):
    """Export combined XML + JSON matches to CSV."""
    fieldnames = [
        "id", "source", "status", "notes", "tags", "assignee",
        "integrated", "variantId", "pluralForm", "text",
        "variableIds", "projectId"
    ]

    with open(csv_path, "w", newline="", encoding="utf-8") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()

        for entry in results:
            xml_id = entry["id"]
            xml_source = entry["source"]

            # No JSON matches → write one row with empty JSON fields
            if not entry["json_matches"]:
                writer.writerow({
                    "id": xml_id,
                    "source": xml_source
                })
                continue

            # Multiple JSON matches → write one row per match
            for match in entry["json_matches"]:
                writer.writerow({
                    "id": xml_id,
                    "source": xml_source,
                    "status": match.get("status", ""),
                    "notes": match.get("notes", ""),
                    "tags": json.dumps(match.get("tags", [])),
                    "assignee": match.get("assignee", ""),
                    "integrated": match.get("integrated", ""),
                    "variantId": match.get("variantId", ""),
                    "pluralForm": match.get("pluralForm", ""),
                    "text": literal_newlines(match.get("text", "")),
                    "variableIds": json.dumps(match.get("variableIds", [])),
                    "projectId": match.get("projectId", "")
                })


def match_ids(xml_messages, json_entries):
    """Match XML message IDs to all JSON entries with same ID."""
    lookup = {}
    for entry in json_entries:
        #only grab if tags contains PROD
        tags = entry.get("tags", [])

        if not isinstance(tags, list):
            continue

        if "PROD" not in tags:
            continue
        
        lookup.setdefault(entry["id"], []).append(entry)

    combined = []
    for msg in xml_messages:
        msg_id = msg["id"]
        matches = lookup.get(msg_id, [])
        combined.append({
            "id": msg_id,
            "source": msg["source"],
            "json_matches": matches
        })

    return combined


def main():
    parser = argparse.ArgumentParser(
        description="Extract messages from .ts file, look up IDs in JSON, export to CSV."
    )

    parser.add_argument("--ts", help="Input .ts XML file")
    parser.add_argument("--json", help="Input JSON file")
    parser.add_argument("-o", "--output", default="output.csv",
                        help="Output CSV file (default: output.csv)")

    args = parser.parse_args()

    ts_path = Path(args.ts_file)
    json_path = Path(args.json_file)
    csv_path = Path(args.output)

    if not ts_path.exists():
        print(f"Error: TS file not found: {ts_path}")
        sys.exit(1)

    if not json_path.exists():
        print(f"Error: JSON file not found: {json_path}")
        sys.exit(1)

    print("Parsing XML...")
    xml_messages = extract_messages_from_ts(ts_path)

    print("Loading JSON...")
    json_entries = load_json_entries(json_path)

    print("Matching IDs...")
    combined = match_ids(xml_messages, json_entries)

    print(f"Exporting CSV → {csv_path}")
    export_to_csv(combined, csv_path)

    print("Done ✅")


if __name__ == "__main__":
    main()

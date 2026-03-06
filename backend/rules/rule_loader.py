import json
import os

RULES_DIR = os.path.join(os.path.dirname(__file__))

SUPPORTED_STYLES = {
    "apa7": "apa7.json",
    "ieee": "ieee.json",
    "vancouver": "vancouver.json"
}

def load_rules(style: str) -> dict:
    style = style.lower().strip()
    filename = SUPPORTED_STYLES.get(style)

    if not filename:
        print(f"Style '{style}' not found, defaulting to APA7")
        filename = "apa7.json"

    filepath = os.path.join(RULES_DIR, filename)

    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)

def list_styles() -> list:
    return list(SUPPORTED_STYLES.keys())
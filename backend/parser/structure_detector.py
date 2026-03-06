import re
import requests
import json


def detect_structure(paragraphs: list) -> list:
    for para in paragraphs:
        para["detected_type"], para["confidence"] = rule_based_detect(para)

    ambiguous = [p for p in paragraphs if p["confidence"] < 0.7]

    if ambiguous:
        llm_results = llm_detect(ambiguous)
        for item in llm_results:
            idx = item.get("index")
            for para in paragraphs:
                if para["index"] == idx:
                    para["detected_type"] = item.get("type", para["detected_type"])
                    para["confidence"] = 0.85
                    break

    return paragraphs


def rule_based_detect(para: dict) -> tuple:
    text = para["text"].strip()
    style = para.get("style", "")
    bold = para.get("bold", False)
    font_size = para.get("font_size") or 12
    text_lower = text.lower().strip()

    # Word heading styles
    if "Heading 1" in style: return "heading_1", 0.99
    if "Heading 2" in style: return "heading_2", 0.99
    if "Heading 3" in style: return "heading_3", 0.99

    # Known section labels
    section_map = {
        "abstract": "abstract_label",
        "introduction": "heading_1",
        "background": "heading_1",
        "literature review": "heading_1",
        "related work": "heading_1",
        "methodology": "heading_1",
        "methods": "heading_1",
        "materials and methods": "heading_1",
        "results": "heading_1",
        "findings": "heading_1",
        "discussion": "heading_1",
        "conclusion": "heading_1",
        "conclusions": "heading_1",
        "acknowledgements": "heading_1",
        "acknowledgments": "heading_1",
        "references": "references_label",
        "bibliography": "references_label",
        "works cited": "references_label",
    }
    if text_lower in section_map:
        return section_map[text_lower], 0.99

    # First paragraph short text = likely title
    if para.get("index") == 0 and len(text) < 150:
        return "title", 0.90

    # Abstract label variations
    if text_lower.startswith("abstract") and len(text) < 30:
        return "abstract_label", 0.95

    # Keywords
    if text_lower.startswith("keyword") or text_lower.startswith("index term"):
        return "keywords", 0.99

    # Numbered headings: "1. Introduction" or "1.1 Methods"
    if re.match(r'^\d+(\.\d+)?\s+[A-Z]', text) and len(text) < 80:
        return "heading_1", 0.90

    # ALL CAPS short text = heading
    if text.isupper() and len(text) < 80 and len(text) > 3:
        return "heading_1", 0.85

    # Reference entry pattern
    if re.match(r'^[A-Z][a-z]+,\s[A-Z][\.\,]', text) and len(text) > 40:
        return "reference_entry", 0.90

    # Short bold text = heading
    if bold and len(text) < 80:
        return "heading_2", 0.82

    # Large font = title
    if font_size >= 14 and len(text) < 150:
        return "title", 0.80

    # Body with citation
    if re.search(r'\([A-Z][a-z]+.*?\d{4}\)', text):
        return "body_with_citation", 0.90

    # Short text without period = likely heading
    if len(text) < 60 and not text.endswith('.') and not re.search(r'\d', text):
        return "heading_unknown", 0.65

    return "body", 0.80


def llm_detect(paragraphs: list) -> list:
    snippet = [{"index": p["index"], "text": p["text"][:200]} for p in paragraphs]

    prompt = f"""Classify each paragraph. Return ONLY a JSON array, nothing else.
Types: title, authors, abstract_label, abstract_body, keywords,
heading_1, heading_2, heading_3, body, body_with_citation,
reference_entry, references_label, figure_caption, table_caption

Example output: [{{"index": 0, "type": "heading_1"}}]

Paragraphs: {json.dumps(snippet)}"""

    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={"model": "phi3:mini", "prompt": prompt, "stream": False},
            timeout=60
        )
        raw = response.json().get("response", "[]")

        # Find the FIRST valid JSON array only
        match = re.search(r'\[[\s\S]*?\]', raw)
        if match:
            return json.loads(match.group())
    except Exception as e:
        print(f"LLM detection error: {e}")
    return []
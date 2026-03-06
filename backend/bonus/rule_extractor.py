import requests
import json
import re
from bs4 import BeautifulSoup

RULE_SCHEMA_TEMPLATE = {
    "name": "",
    "version": "2024",
    "typography": {
        "font": "Times New Roman",
        "size": 12,
        "line_spacing": 2.0,
        "margins_inches": 1.0
    },
    "abstract": {
        "max_words": 250,
        "label": "Abstract",
        "label_bold": True,
        "label_centered": True,
        "no_indent": True,
        "keywords_prefix": "Keywords:"
    },
    "headings": {
        "level1": {"bold": True, "centered": True, "case": "title", "italic": False},
        "level2": {"bold": True, "centered": False, "case": "title", "italic": False},
        "level3": {"bold": True, "centered": False, "case": "title", "italic": True}
    },
    "citations": {
        "style": "author-date",
        "format": "({author}, {year})",
        "et_al_threshold": 3,
        "et_al_suffix": "et al.",
        "multiple_separator": "; "
    },
    "references": {
        "hanging_indent": True,
        "alphabetical": True,
        "label": "References",
        "label_bold": True,
        "label_centered": True,
        "journal_article": "{authors} ({year}). {title}. {journal}, {volume}({issue}), {pages}. {doi}"
    },
    "title_page": {
        "title_centered": True,
        "title_bold": True,
        "author_centered": True,
        "institution_centered": True
    }
}

def scrape_journal_page(url: str) -> str:
    """Scrape text content from journal Instructions for Authors page."""
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        response = requests.get(url, headers=headers, timeout=15)
        soup = BeautifulSoup(response.text, "lxml")

        # Remove nav, footer, scripts
        for tag in soup(["script", "style", "nav", "footer", "header"]):
            tag.decompose()

        text = soup.get_text(separator="\n", strip=True)
        # Limit to 4000 chars for LLM context
        return text[:4000]
    except Exception as e:
        return f"Error scraping page: {e}"

def extract_rules_from_url(url: str) -> dict:
    """
    Scrape journal page and use local LLM to extract
    formatting rules into our JSON schema.
    """
    print(f"Scraping: {url}")
    page_text = scrape_journal_page(url)

    if page_text.startswith("Error"):
        return {"error": page_text}

    prompt = f"""You are an academic formatting expert.
Extract manuscript formatting rules from this journal guide text.
Return ONLY a valid JSON object matching this exact schema:
{json.dumps(RULE_SCHEMA_TEMPLATE, indent=2)}

Fill in all fields based on what you find in the text.
If a rule is not mentioned, keep the default value from the schema.
Set "name" to the journal name if found.

Journal guide text:
{page_text}

Return ONLY the JSON object, no explanation, no markdown."""

    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "phi3:mini",
                "prompt": prompt,
                "stream": False
            },
            timeout=120
        )
        raw = response.json().get("response", "")

        # Extract JSON from response
        match = re.search(r'\{.*\}', raw, re.DOTALL)
        if match:
            extracted = json.loads(match.group())
            # Ensure name is set
            if not extracted.get("name"):
                extracted["name"] = "Custom Journal"
            return extracted
        else:
            return {**RULE_SCHEMA_TEMPLATE, "name": "Custom Journal"}

    except Exception as e:
        print(f"LLM extraction error: {e}")
        return {**RULE_SCHEMA_TEMPLATE, "name": "Custom Journal"}

def save_custom_rules(rules: dict, filename: str) -> str:
    """Save extracted rules to rules directory."""
    import os
    rules_dir = os.path.join(os.path.dirname(__file__), '..', 'rules')
    filepath = os.path.join(rules_dir, filename)
    with open(filepath, 'w') as f:
        json.dump(rules, f, indent=2)
    return filepath
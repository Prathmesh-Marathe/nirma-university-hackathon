import re

def parse_citations(paragraphs: list) -> list:
    """Extract all in-text citations from body paragraphs."""
    citations = []
    for para in paragraphs:
        if para.get("detected_type") in ["body", "body_with_citation"]:
            found = extract_citations_from_text(para["text"])
            citations.extend(found)
    return citations

def extract_citations_from_text(text: str) -> list:
    citations = []
    # APA style: (Smith, 2020) or (Smith & Jones, 2020) or (Smith et al., 2020)
    apa_pattern = r'\(([A-Z][a-zA-Z\s\&]+(?:et al\.)?),?\s*(\d{4}[a-z]?)(?:,\s*p+\.\s*\d+)?\)'
    for match in re.finditer(apa_pattern, text):
        citations.append({
            "author": match.group(1).strip(),
            "year": match.group(2).strip(),
            "raw": match.group(0),
            "style": "apa"
        })

    # IEEE/Vancouver numeric: [1] or [1,2] or (1)
    numeric_pattern = r'[\[\(](\d+(?:,\s*\d+)*)[\]\)]'
    for match in re.finditer(numeric_pattern, text):
        numbers = [n.strip() for n in match.group(1).split(",")]
        for num in numbers:
            citations.append({
                "number": num,
                "raw": match.group(0),
                "style": "numeric"
            })
    return citations

def parse_references(paragraphs: list) -> list:
    """Extract all reference entries."""
    references = []
    in_references = False

    for para in paragraphs:
        ptype = para.get("detected_type", "")
        if ptype == "references_label":
            in_references = True
            continue
        if in_references and ptype == "reference_entry":
            ref = parse_single_reference(para["text"])
            references.append(ref)

    return references

def parse_single_reference(text: str) -> dict:
    ref = {"raw": text, "author": "", "year": "", "title": ""}

    # APA format: Author, A. (Year). Title...
    apa_match = re.match(
        r'^([A-Z][a-zA-Z\s,\.\&]+?)\s*\((\d{4}[a-z]?)\)\.\s*(.+?)[\.\?!]',
        text
    )
    if apa_match:
        ref["author"] = apa_match.group(1).strip()
        ref["year"] = apa_match.group(2).strip()
        ref["title"] = apa_match.group(3).strip()

    # Extract DOI if present
    doi_match = re.search(r'https?://doi\.org/\S+', text)
    if doi_match:
        ref["doi"] = doi_match.group(0)

    return ref

def reformat_citation_apa(citation: dict) -> str:
    author = citation.get("author", "")
    year = citation.get("year", "")
    # Handle et al
    if "&" in author:
        parts = author.split("&")
        author = f"{parts[0].strip()} & {parts[1].strip()}"
    return f"({author}, {year})"

def reformat_citation_numeric(citation: dict, number: int) -> str:
    return f"[{number}]"
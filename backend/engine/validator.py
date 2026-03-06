def validate(citations: list, references: list) -> dict:
    issues = []
    
    # Separate APA vs numeric citations
    apa_cites = [c for c in citations if c.get("style") == "apa"]
    
    if apa_cites and references:
        issues.extend(check_apa_consistency(apa_cites, references))

    # Compute score
    total_checks = max(len(citations) + len(references), 1)
    penalty = len(issues)
    score = max(0, round((1 - penalty / total_checks) * 100))

    return {
        "score": score,
        "issues": issues,
        "total_citations": len(citations),
        "total_references": len(references)
    }

def check_apa_consistency(citations: list, references: list) -> list:
    issues = []

    # Build lookup keys from references
    ref_keys = set()
    for ref in references:
        author = ref.get("author", "").split(",")[0].strip()
        year = ref.get("year", "").strip()
        if author and year:
            ref_keys.add((author.lower(), year))

    # Check each citation has a matching reference
    seen_cites = set()
    for cite in citations:
        author = cite.get("author", "").split(",")[0].strip()
        year = cite.get("year", "").strip()
        key = (author.lower(), year)

        if key in seen_cites:
            continue
        seen_cites.add(key)

        if key not in ref_keys:
            issues.append({
                "type": "missing_reference",
                "message": f"Citation ({cite['author']}, {year}) has no matching reference entry",
                "raw": cite.get("raw", "")
            })

    # Check each reference is cited
    cite_keys = set()
    for cite in citations:
        author = cite.get("author", "").split(",")[0].strip()
        year = cite.get("year", "").strip()
        cite_keys.add((author.lower(), year))

    for ref in references:
        author = ref.get("author", "").split(",")[0].strip()
        year = ref.get("year", "").strip()
        key = (author.lower(), year)
        if key and key not in cite_keys:
            issues.append({
                "type": "orphan_reference",
                "message": f"Reference ({ref['author']}, {year}) is never cited in text",
                "raw": ref.get("raw", "")[:80]
            })

    return issues
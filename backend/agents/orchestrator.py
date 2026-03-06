from parser.docx_parser import extract_content
from parser.structure_detector import detect_structure
from rules.rule_loader import load_rules
from engine.formatter import RuleEngine
from engine.citation_parser import parse_citations, parse_references
from engine.validator import validate
from writer.docx_writer import write_docx

def run_pipeline(input_path: str, output_path: str, style: str) -> dict:
    print(f"\n{'='*50}")
    print(f"Starting pipeline: {style.upper()}")
    print(f"{'='*50}")

    # Step 1: Parse
    print("Step 1: Parsing document...")
    raw = extract_content(input_path)
    print(f"  Found {len(raw['paragraphs'])} paragraphs, {len(raw['tables'])} tables")

    # Step 2: Detect structure
    print("Step 2: Detecting structure...")
    paragraphs = detect_structure(raw["paragraphs"])
    types_found = set(p["detected_type"] for p in paragraphs)
    print(f"  Detected types: {types_found}")

    # Step 3: Load rules
    print(f"Step 3: Loading {style} rules...")
    rules = load_rules(style)
    print(f"  Loaded: {rules['name']}")

    # Step 4: Format
    print("Step 4: Applying formatting rules...")
    engine = RuleEngine(rules)
    formatted_paragraphs = engine.run(paragraphs)
    print(f"  Applied {len(engine.change_log)} changes")

    # Step 5: Citations
    print("Step 5: Processing citations...")
    citations = parse_citations(formatted_paragraphs)
    references = parse_references(formatted_paragraphs)
    print(f"  Found {len(citations)} citations, {len(references)} references")

    # Step 6: Validate
    print("Step 6: Validating consistency...")
    validation = validate(citations, references)
    print(f"  Compliance score: {validation['score']}%")
    print(f"  Issues found: {len(validation['issues'])}")

    # Step 7: Write output
    print("Step 7: Writing formatted document...")
    write_docx(formatted_paragraphs, raw["tables"], rules, output_path)
    print(f"  Output saved: {output_path}")

    return {
        "score": validation["score"],
        "changes": engine.change_log,
        "issues": validation["issues"],
        "stats": {
            "paragraphs": len(paragraphs),
            "citations": len(citations),
            "references": len(references),
            "changes_made": len(engine.change_log),
            "issues": len(validation["issues"])
        }
    }
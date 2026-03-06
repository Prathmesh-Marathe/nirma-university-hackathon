from docx import Document
import fitz  # PyMuPDF
import os

def extract_content(filepath: str) -> dict:
    ext = os.path.splitext(filepath)[1].lower()
    if ext == ".docx":
        return extract_from_docx(filepath)
    elif ext == ".pdf":
        return extract_from_pdf(filepath)
    else:
        return extract_from_text(filepath)

def extract_from_docx(filepath: str) -> dict:
    doc = Document(filepath)
    paragraphs = []

    for i, para in enumerate(doc.paragraphs):
        if not para.text.strip():
            continue
        bold = any(run.bold for run in para.runs if run.text.strip())
        italic = any(run.italic for run in para.runs if run.text.strip())
        font_size = None
        for run in para.runs:
            if run.font.size:
                font_size = run.font.size.pt
                break
        paragraphs.append({
            "index": i,
            "text": para.text.strip(),
            "style": para.style.name,
            "bold": bold,
            "italic": italic,
            "font_size": font_size,
            "alignment": str(para.alignment),
            "confidence": 0.0,
            "detected_type": None
        })

    tables = []
    for t_idx, table in enumerate(doc.tables):
        rows = []
        for row in table.rows:
            rows.append([cell.text.strip() for cell in row.cells])
        tables.append({"index": t_idx, "rows": rows})

    return {
        "paragraphs": paragraphs,
        "tables": tables,
        "source": "docx"
    }

def extract_from_pdf(filepath: str) -> dict:
    doc = fitz.open(filepath)
    paragraphs = []
    idx = 0
    for page in doc:
        blocks = page.get_text("dict")["blocks"]
        for block in blocks:
            if block.get("type") == 0:
                for line in block.get("lines", []):
                    text = " ".join(s["text"] for s in line["spans"]).strip()
                    if not text:
                        continue
                    size = line["spans"][0]["size"] if line["spans"] else 12
                    bold = bool(line["spans"][0]["flags"] & 2**4) if line["spans"] else False
                    paragraphs.append({
                        "index": idx,
                        "text": text,
                        "style": "Normal",
                        "bold": bold,
                        "italic": False,
                        "font_size": size,
                        "alignment": "None",
                        "confidence": 0.0,
                        "detected_type": None
                    })
                    idx += 1
    return {"paragraphs": paragraphs, "tables": [], "source": "pdf"}

def extract_from_text(filepath: str) -> dict:
    with open(filepath, "r", encoding="utf-8") as f:
        lines = f.readlines()
    paragraphs = [
        {"index": i, "text": line.strip(), "style": "Normal",
         "bold": False, "italic": False, "font_size": 12,
         "alignment": "None", "confidence": 0.0, "detected_type": None}
        for i, line in enumerate(lines) if line.strip()
    ]
    return {"paragraphs": paragraphs, "tables": [], "source": "txt"}
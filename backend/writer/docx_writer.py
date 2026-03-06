from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

def write_docx(paragraphs: list, tables: list, rules: dict, output_path: str):
    doc = Document()
    typography = rules.get("typography", {})
    font_name = typography.get("font", "Times New Roman")
    font_size = typography.get("size", 12)
    margin = Inches(typography.get("margins_inches", 1.0))

    # Set document margins
    for section in doc.sections:
        section.top_margin = margin
        section.bottom_margin = margin
        section.left_margin = margin
        section.right_margin = margin

    # Set default Normal style
    normal_style = doc.styles["Normal"]
    normal_style.font.name = font_name
    normal_style.font.size = Pt(font_size)

    # Write each paragraph
    for para_data in paragraphs:
        write_paragraph(doc, para_data, rules)

    # Preserve tables
    for table_data in tables:
        write_table(doc, table_data)

    doc.save(output_path)
    print(f"Document saved: {output_path}")


def write_paragraph(doc, para_data: dict, rules: dict):
    text = para_data.get("text", "").strip()
    if not text:
        return

    ptype = para_data.get("detected_type", "body")
    typography = rules.get("typography", {})
    font_name = typography.get("font", "Times New Roman")
    font_size = typography.get("size", 12)
    line_spacing = typography.get("line_spacing", 2.0)

    para = doc.add_paragraph()

    # ── Set paragraph format based on type ──
    if ptype == "title":
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = para.add_run(text)
        run.bold = True
        run.font.name = font_name
        run.font.size = Pt(font_size + 2)

    elif ptype in ["heading_1", "heading_unknown"]:
        heading_rules = rules.get("headings", {}).get("level1", {})
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER if heading_rules.get("centered", True) else WD_ALIGN_PARAGRAPH.LEFT
        run = para.add_run(text.upper() if heading_rules.get("case") == "upper" else text.title())
        run.bold = heading_rules.get("bold", True)
        run.italic = heading_rules.get("italic", False)
        run.font.name = font_name
        run.font.size = Pt(font_size)

    elif ptype == "heading_2":
        heading_rules = rules.get("headings", {}).get("level2", {})
        para.alignment = WD_ALIGN_PARAGRAPH.LEFT
        run = para.add_run(text.title())
        run.bold = heading_rules.get("bold", True)
        run.italic = heading_rules.get("italic", False)
        run.font.name = font_name
        run.font.size = Pt(font_size)

    elif ptype == "heading_3":
        heading_rules = rules.get("headings", {}).get("level3", {})
        para.alignment = WD_ALIGN_PARAGRAPH.LEFT
        run = para.add_run(text.title())
        run.bold = heading_rules.get("bold", True)
        run.italic = heading_rules.get("italic", True)
        run.font.name = font_name
        run.font.size = Pt(font_size)

    elif ptype == "abstract_label":
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = para.add_run("Abstract")
        run.bold = True
        run.font.name = font_name
        run.font.size = Pt(font_size)

    elif ptype == "abstract_body":
        para.paragraph_format.first_line_indent = Inches(0)
        _set_line_spacing(para, line_spacing, font_size)
        run = para.add_run(text)
        run.font.name = font_name
        run.font.size = Pt(font_size)

    elif ptype == "keywords":
        run = para.add_run(text)
        run.italic = True
        run.font.name = font_name
        run.font.size = Pt(font_size)

    elif ptype == "references_label":
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = para.add_run("References")
        run.bold = True
        run.font.name = font_name
        run.font.size = Pt(font_size)

    elif ptype == "reference_entry":
        # Hanging indent for APA
        para.paragraph_format.left_indent = Inches(0.5)
        para.paragraph_format.first_line_indent = Inches(-0.5)
        run = para.add_run(text)
        run.font.name = font_name
        run.font.size = Pt(font_size)

    else:
        # Body text — first line indent + double spacing
        para.paragraph_format.first_line_indent = Inches(0.5)
        _set_line_spacing(para, line_spacing, font_size)
        run = para.add_run(text)
        run.font.name = font_name
        run.font.size = Pt(font_size)

    # Add spacing after paragraphs
    para.paragraph_format.space_after = Pt(0)


def _set_line_spacing(para, line_spacing: float, font_size: int):
    from docx.shared import Pt
    para.paragraph_format.line_spacing = Pt(font_size * line_spacing)


def write_table(doc, table_data: dict):
    rows = table_data.get("rows", [])
    if not rows:
        return
    cols = max(len(row) for row in rows)
    if cols == 0:
        return
    table = doc.add_table(rows=len(rows), cols=cols)
    table.style = "Table Grid"
    for i, row in enumerate(rows):
        for j, cell_text in enumerate(row):
            if j < cols:
                table.rows[i].cells[j].text = cell_text
    doc.add_paragraph()
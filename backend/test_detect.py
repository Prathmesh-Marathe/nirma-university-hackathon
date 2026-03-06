from parser.docx_parser import extract_content
from parser.structure_detector import detect_structure

raw = extract_content('test_manuscript.docx')
detected = detect_structure(raw['paragraphs'])
for p in detected:
    t = p['detected_type']
    txt = p['text'][:60]
    print(f'{t:25} | {txt}')

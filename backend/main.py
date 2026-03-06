from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
import os, shutil, uuid

app = FastAPI(title="Fix My Format - Agent Paperpal")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = "temp_uploads"
OUTPUT_DIR = "temp_outputs"
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

@app.get("/")
def root():
    return {"status": "Agent Paperpal is running!"}

@app.get("/health")
def health():
    return {"status": "ok", "ollama": check_ollama()}

def check_ollama():
    try:
        import requests
        r = requests.get("http://localhost:11434/api/tags", timeout=3)
        return "connected" if r.status_code == 200 else "error"
    except:
        return "not running"

@app.post("/format")
async def format_manuscript(
    file: UploadFile = File(...),
    style_guide: str = Form(default="apa7")
):
    # Save uploaded file locally — never leaves this machine
    file_id = str(uuid.uuid4())
    ext = os.path.splitext(file.filename)[1]
    input_path = os.path.join(UPLOAD_DIR, f"{file_id}{ext}")
    output_path = os.path.join(OUTPUT_DIR, f"{file_id}_formatted.docx")

    with open(input_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    try:
        from agents.orchestrator import run_pipeline
        result = run_pipeline(input_path, output_path, style_guide)
        return {
            "file_id": file_id,
            "compliance_score": result["score"],
            "changes": result["changes"],
            "issues": result["issues"],
            "stats": result["stats"]
        }
    except Exception as e:
        return {"error": str(e)}
    finally:
        # Clean up input file — privacy
        if os.path.exists(input_path):
            os.remove(input_path)

@app.get("/download/{file_id}")
def download(file_id: str):
    path = os.path.join(OUTPUT_DIR, f"{file_id}_formatted.docx")
    if os.path.exists(path):
        return FileResponse(path, filename="formatted_manuscript.docx")
    return {"error": "File not found"}

@app.post("/extract-rules")
async def extract_rules(url: str = Form(...), journal_name: str = Form(default="")):
    """Extract formatting rules from any journal's Instructions for Authors URL."""
    from bonus.rule_extractor import extract_rules_from_url, save_custom_rules
    import re

    rules = extract_rules_from_url(url)

    if "error" in rules:
        return {"error": rules["error"]}

    if journal_name:
        rules["name"] = journal_name

    # Save as custom style
    safe_name = re.sub(r'[^a-z0-9]', '_', journal_name.lower() or "custom")
    filename = f"{safe_name}.json"
    save_custom_rules(rules, filename)

    return {
        "message": f"Rules extracted for {rules['name']}",
        "style_key": safe_name,
        "rules": rules
    }

@app.get("/styles")
def list_styles():
    """List all available style guides."""
    from rules.rule_loader import list_styles
    import os, json
    styles = []
    rules_dir = "rules"
    for f in os.listdir(rules_dir):
        if f.endswith(".json"):
            with open(os.path.join(rules_dir, f)) as fp:
                data = json.load(fp)
                styles.append({
                    "key": f.replace(".json", ""),
                    "name": data.get("name", f)
                })
    return {"styles": styles}

@app.get("/docs-ui")
def docs():
    return {"message": "Visit /docs for full API documentation"}
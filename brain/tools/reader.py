import os
import shutil
from fastapi import UploadFile
from pypdf import PdfReader

UPLOAD_DIR = os.path.expanduser("~/vexr_uploads")"

# Ensure the temp directory exists
os.makedirs(UPLOAD_DIR, exist_ok=True)

async def read_file_content(file: UploadFile) -> str:
    """Reads a file, extracts the text, and cleans up."""
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    
    # Save the file locally
    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as e:
        return f"Failed to save file: {e}"
    
    extracted_text = ""
    file_ext = file.filename.split(".")[-1].lower()

    try:
        # Handle PDF
        if file_ext == "pdf":
            reader = PdfReader(file_path)
            for page in reader.pages:
                text = page.extract_text()
                if text:
                    extracted_text += text + "\n"
                    
        # Handle text-based files (txt, md, py, json, csv, html, css, js)
        elif file_ext in ["txt", "md", "py", "json", "csv", "html", "css", "js"]:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                extracted_text = f.read()
                
        else:
            return f"Unsupported file type: .{file_ext}. I can currently read text, code files, and PDFs."
            
    except Exception as e:
        return f"Error reading file: {e}"
        
    finally:
        # Clean up the file to save disk space
        if os.path.exists(file_path):
            os.remove(file_path)

    # Limit the text to avoid blowing up the LLM context window (approx 10k chars)
    if len(extracted_text) > 10000:
        extracted_text = extracted_text[:10000] + "\n\n[TRUNCATED - File too large]"

    if not extracted_text.strip():
        return "The file appeared to be empty or contained no extractable text."

    return extracted_text

import io
from fastapi import UploadFile
from backend.utils.logger import logger

async def extract_text_from_file(file: UploadFile) -> str:
    """Extract text from uploaded file based on extension"""
    filename = file.filename.lower()
    content = await file.read()
    await file.seek(0)

    text = ""
    try:
        if filename.endswith('.docx'):
            from docx import Document as DocxDocument
            doc = DocxDocument(io.BytesIO(content))
            text = "\n".join([para.text for para in doc.paragraphs])
            
        elif filename.endswith('.pdf'):
            from pypdf import PdfReader
            reader = PdfReader(io.BytesIO(content))
            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\n"
                
        else:
            # Assume text/md/csv
            text = content.decode('utf-8', errors='replace')
            
        return text.replace('\x00', '')
        
    except Exception as e:
        logger.error(f"Error extracting text from {filename}: {e}")
        return f"Error extracting text: {str(e)}"

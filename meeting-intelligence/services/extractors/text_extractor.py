import io
import logging
from fastapi import UploadFile

logger = logging.getLogger(__name__)

async def extract_text_from_file(file: UploadFile) -> str:
    """Extract text from uploaded file based on extension"""
    filename = file.filename.lower()
    content = await file.read()
    await file.seek(0) # Reset just in case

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
            
        # Sanitize: Remove null bytes which kill Postgres/SQLite strings
        text = text.replace('\x00', '')
        return text
        
    except Exception as e:
        logger.error(f"Error extracting text from {filename}: {e}")
        # Fallback
        return f"Error extracting text: {str(e)}"

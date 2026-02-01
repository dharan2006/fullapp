import docx
import chardet
from fastapi import UploadFile
import io
import logging

logger = logging.getLogger(__name__)

# Try PyMuPDF first (most reliable)
try:
    import fitz  # PyMuPDF
    HAS_PYMUPDF = True
except ImportError:
    HAS_PYMUPDF = False

# Fallback PDF readers
try:
    from pypdf import PdfReader
    HAS_PYPDF = True
except ImportError:
    HAS_PYPDF = False
    try:
        import PyPDF2
    except ImportError:
        pass

# OCR support for scanned PDFs
try:
    import pytesseract
    from pdf2image import convert_from_bytes
    HAS_OCR = True
except ImportError:
    HAS_OCR = False

# Try pandas for tabular data
try:
    import pandas as pd
    HAS_PANDAS = True
except ImportError:
    HAS_PANDAS = False

async def extract_text_from_file(file: UploadFile) -> str:
    """Extract text from PDF, DOCX, TXT, CSV, or EXCEL"""
    content = await file.read()
    filename = file.filename.lower()
    
    if filename.endswith('.pdf'):
        return _extract_from_pdf(content)
    elif filename.endswith('.docx'):
        return _extract_from_docx(content)
    elif filename.endswith('.txt'):
        return _extract_from_txt(content)
    elif filename.endswith('.csv'):
        return _extract_from_csv(content)
    elif filename.endswith('.xlsx') or filename.endswith('.xls'):
        return _extract_from_excel(content)
    else:
        raise ValueError(f"Unsupported file type: {filename}. Supported: PDF, DOCX, TXT, CSV, XLS, XLSX")

def _extract_from_csv(content: bytes) -> str:
    """Extract text from CSV file"""
    if not HAS_PANDAS:
        raise ImportError("pandas is required for CSV processing")
    try:
        df = pd.read_csv(io.BytesIO(content))
        # Convert to string representation (limit rows if too large?)
        return df.to_string(index=False) 
    except Exception as e:
        logger.error(f"CSV extraction failed: {e}")
        return ""

def _extract_from_excel(content: bytes) -> str:
    """Extract text from Excel file"""
    if not HAS_PANDAS:
        raise ImportError("pandas is required for Excel processing")
    try:
        # Load all sheets
        xls = pd.ExcelFile(io.BytesIO(content))
        text = ""
        for sheet_name in xls.sheet_names:
            df = pd.read_excel(xls, sheet_name=sheet_name)
            text += f"\n--- Sheet: {sheet_name} ---\n"
            text += df.to_string(index=False) + "\n"
        return text
    except Exception as e:
        logger.error(f"Excel extraction failed: {e}")
        return ""

def _extract_from_pdf(content: bytes) -> str:
    """
    Extract text from PDF using best available method:
    1. PyMuPDF (fast, handles most PDFs)
    2. OCR fallback (for scanned/image PDFs)
    3. pypdf/PyPDF2 fallback
    """
    text = ""
    
    # Method 1: PyMuPDF (best for regular PDFs)
    if HAS_PYMUPDF:
        try:
            text = _extract_with_pymupdf(content)
            if text and len(text.strip()) > 50:
                logger.info(f"PyMuPDF extracted {len(text)} characters")
                return text.strip()
        except Exception as e:
            logger.warning(f"PyMuPDF failed: {e}")
    
    # Method 2: OCR (for scanned/image PDFs)
    if HAS_OCR and (not text or len(text.strip()) < 50):
        try:
            ocr_text = _extract_with_ocr(content)
            if ocr_text and len(ocr_text.strip()) > len(text.strip()):
                logger.info(f"OCR extracted {len(ocr_text)} characters")
                return ocr_text.strip()
        except Exception as e:
            logger.warning(f"OCR failed: {e}")
    
    # Method 3: pypdf/PyPDF2 fallback
    if not text or len(text.strip()) < 50:
        try:
            text = _extract_with_pypdf(content)
            if text:
                logger.info(f"pypdf extracted {len(text)} characters")
        except Exception as e:
            logger.warning(f"pypdf failed: {e}")
    
    return text.strip() if text else ""

def _extract_with_pymupdf(content: bytes) -> str:
    """Extract text using PyMuPDF (fitz)"""
    doc = fitz.open(stream=content, filetype="pdf")
    text = ""
    
    for page_num in range(len(doc)):
        page = doc[page_num]
        # Standard text extraction
        page_text = page.get_text("text")
        if page_text:
            text += page_text + "\n"
    
    # If empty, try block extraction
    if not text.strip():
        for page_num in range(len(doc)):
            page = doc[page_num]
            blocks = page.get_text("blocks")
            for block in blocks:
                if len(block) >= 5 and isinstance(block[4], str):
                    text += block[4] + "\n"
    
    doc.close()
    return text

def _extract_with_ocr(content: bytes) -> str:
    """Extract text using OCR (Tesseract) - for scanned PDFs"""
    if not HAS_OCR:
        return ""
    
    # Convert PDF pages to images
    try:
        images = convert_from_bytes(content, dpi=200)
    except Exception as e:
        logger.error(f"PDF to image conversion failed: {e}")
        return ""
    
    text = ""
    for i, image in enumerate(images):
        try:
            # OCR each page
            page_text = pytesseract.image_to_string(image, lang='eng')
            if page_text:
                text += f"\n--- Page {i+1} ---\n{page_text}"
        except Exception as e:
            logger.warning(f"OCR failed for page {i+1}: {e}")
    
    return text

def _extract_with_pypdf(content: bytes) -> str:
    """Extract text using pypdf or PyPDF2"""
    try:
        if HAS_PYPDF:
            from pypdf import PdfReader
            reader = PdfReader(io.BytesIO(content))
        else:
            import PyPDF2
            reader = PyPDF2.PdfReader(io.BytesIO(content))
        
        text = ""
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
        return text
    except Exception as e:
        logger.error(f"pypdf extraction failed: {e}")
        return ""

def _extract_from_docx(content: bytes) -> str:
    """Extract text from DOCX file including tables"""
    doc = docx.Document(io.BytesIO(content))
    text = ""
    
    # Extract paragraphs
    for para in doc.paragraphs:
        if para.text.strip():
            text += para.text + "\n"
    
    # Extract tables
    for table in doc.tables:
        for row in table.rows:
            row_text = [cell.text.strip() for cell in row.cells if cell.text.strip()]
            if row_text:
                text += " | ".join(row_text) + "\n"
    
    return text.strip()

def _extract_from_txt(content: bytes) -> str:
    """Extract text from TXT file with encoding detection"""
    result = chardet.detect(content)
    encoding = result['encoding'] or 'utf-8'
    try:
        return content.decode(encoding).strip()
    except:
        return content.decode('utf-8', errors='ignore').strip()

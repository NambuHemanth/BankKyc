import re, pytesseract
from PIL import Image
from io import BytesIO
from kyc_app.storage import load_file

def ocr_image(path: str, lang: str = "eng") -> str:
    raw_bytes = load_file(path)          # decrypt
    img = Image.open(BytesIO(raw_bytes)) # open from memory
    return pytesseract.image_to_string(img.convert("L"), lang=lang)

def ocr_pdf(path: str, lang: str = "eng") -> str:
    from pdf2image import convert_from_path
    pages = convert_from_path(path, dpi=300)
    return "".join(pytesseract.image_to_string(p.convert("L"), lang=lang) for p in pages[:2])

def clean_ocr_text(ocr_text: str) -> str:
    cleaned = re.sub(r'(\d\s*){4,}', ' ', ocr_text)
    cleaned = re.sub(r'[^A-Za-z0-9:/\n ]', ' ', cleaned)
    cleaned = re.sub(r'\s+', ' ', cleaned).strip()
    return cleaned

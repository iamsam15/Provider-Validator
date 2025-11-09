import pdfplumber
import pytesseract
from PIL import Image


def ocr_pdf_first_page(path):
    text = ""
    with pdfplumber.open(path) as pdf:
        page = pdf.pages[0]
        pil = page.to_image(resolution=150).original
        text = pytesseract.image_to_string(pil)
    return text 
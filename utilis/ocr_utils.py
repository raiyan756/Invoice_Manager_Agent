import pytesseract
from PIL import Image, ImageFilter, ImageOps

def preprocess(img: Image.Image) -> Image.Image:
    # simple denoise/threshold to improve OCR; tune as needed
    gray = ImageOps.grayscale(img)
    sharp = gray.filter(ImageFilter.MedianFilter(size=3))
    return ImageOps.autocontrast(sharp)

def ocr_image(img: Image.Image) -> str:
    clean = preprocess(img)
    config = "--psm 6"  # assume a block of text
    text = pytesseract.image_to_string(clean, config=config, lang="eng")
    return text

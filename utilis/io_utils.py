#goal is to accept images and multipages pdf
from pdf2image import convert_from_bytes
from PIL import Image
import io

def load_file(file):
    results = []

    for pi in file :
        date = pi.read()

        if pi.type == "application/pdf" or pi.name.lower().endswith(".pdf"):
            pages = convert_from_bytes(date,dpi=300)
            results.append((pi.name,pages))
        else:
            img = Image.open(io.BytesIO(date)).convert("RGB")
            results.append((pi.name,[img]))
    return results
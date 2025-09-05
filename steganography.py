# steganography.py

from PIL import Image
from stegano import lsb

def hide_data(image_path, data, output_path):
    image = Image.open(image_path)
    secret = lsb.hide(image_path, data)
    secret.save(output_path)

def extract_data(image_path):
    return lsb.reveal(image_path)

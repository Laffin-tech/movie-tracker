# make_icons.py: run once from the project folder (pip install pillow first)
from pathlib import Path
from PIL import Image, ImageDraw

Path("static/icons").mkdir(parents=True, exist_ok=True)
for size in (192, 512):
    img = Image.new("RGB", (size, size), "#1d3557")
    draw = ImageDraw.Draw(img)
    draw.rectangle([size * 0.2, size * 0.3, size * 0.8, size * 0.7], fill="#f4a261")
    img.save(f"static/icons/icon-{size}.png")
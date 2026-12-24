"""Overlay a labelled pixel grid on an image crop for measuring. usage: grid.py src out x0 y0 x1 y1 scale step"""
import sys
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS = None
src, out = sys.argv[1], sys.argv[2]
x0, y0, x1, y1 = map(int, sys.argv[3:7]); sc = float(sys.argv[7]); step = int(sys.argv[8])
im = Image.open(src).convert('RGB').crop((x0, y0, x1, y1))
im = im.resize((int(im.width * sc), int(im.height * sc)))
d = ImageDraw.Draw(im)
for x in range((x0 // step + 1) * step, x1, step):
    X = (x - x0) * sc; d.line([(X, 0), (X, im.height)], fill=(255, 0, 0) if x % (step*5)==0 else (255,160,160), width=1); d.text((X + 2, 2), str(x), fill=(200, 0, 0))
for y in range((y0 // step + 1) * step, y1, step):
    Y = (y - y0) * sc; d.line([(0, Y), (im.width, Y)], fill=(0, 0, 255) if y % (step*5)==0 else (160,160,255), width=1); d.text((2, Y + 2), str(y), fill=(0, 0, 200))
im.save(out, quality=90)

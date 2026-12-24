"""python placa_vertical.py foto.jpg salida.jpg x0 x1 [y]  -> encuadra la foto entre x0 y x1 (0 a 1) y extiende el fondo."""
import sys
from PIL import Image, ImageFilter, ImageDraw
src, out, x0, x1 = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]); W, H = 1160, 1920
a = Image.open(src).convert('RGB'); a = a.crop((int(a.width*x0), 0, int(a.width*x1), a.height))
a = a.resize((W, round(a.height*W/a.width)), Image.LANCZOS); y = int(sys.argv[5]) if len(sys.argv) > 5 else (H-a.height)//2
f = Image.new('RGB', (W, H)); b = min(a.height//8, 90)
f.paste(a.crop((0, 0, W, b)).resize((W, y+200)), (0, 0)); yb = y+a.height
f.paste(a.crop((0, a.height-b, W, a.height)).resize((W, H-yb+200)), (0, yb-200)); f = f.filter(ImageFilter.GaussianBlur(45))
m = Image.new('L', a.size, 255); d = ImageDraw.Draw(m)
for i in range(120):
    v = int(255*i/120); d.line((0, i, W, i), fill=v); d.line((0, a.height-1-i, W, a.height-1-i), fill=v)
f.paste(a, (0, y), m); f.save(out, quality=95)

"""Fotos de perfil y portadas de destacados. Uso: python herramientas/perfil.py  -> carpeta perfil/
Cuenta personal: sin logos ni formas de marca. Cada pieza son dos máscaras (blanco y rojo) sobre un fondo."""
import math
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
SAL = Path(__file__).resolve().parent.parent/'perfil'
S, W = 4, 1080                              # se dibuja a 4x y se reduce
GRAFITO, ROJO = ((17, 22, 30), (38, 50, 64)), (214, 0, 28)
FONDO_ROJO = ((226, 10, 38), (176, 0, 22))

def fondo(colores, h):
    im = Image.new('RGB', (1, h)); im.putdata([tuple(round(a+(b-a)*y/h) for a, b in zip(*colores)) for y in range(h)])
    return im.resize((W, h))

def mascara(h): m = Image.new('L', (W*S, h*S)); return m, ImageDraw.Draw(m)
def esc(ps): return [(x*S, y*S) for x, y in ps]
def disco(d, x, y, r, c=255): d.ellipse([(x-r)*S, (y-r)*S, (x+r)*S, (y+r)*S], fill=c)
def caja(d, x0, y0, x1, y1, r, c=255): d.rounded_rectangle([x0*S, y0*S, x1*S, y1*S], r*S, fill=c)
def linea(d, ps, g, c=255):                 # trazo con puntas y uniones redondas
    d.line(esc(ps), fill=c, width=round(g*S), joint='curve')
    for x, y in ps: disco(d, x, y, g/2, c)

def redondear(m, r):                        # suaviza las esquinas de toda la máscara
    return m.filter(ImageFilter.GaussianBlur(r*S)).point(lambda v: 255 if v > 127 else 0)

def curva(*p, n=40):                        # Bézier cúbica
    return [tuple((1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*e for a, b, c, e in zip(*p)) for t in (i/n for i in range(n+1))]

def centrar(m, cx, cy):                     # centra lo dibujado en (cx, cy)
    x0, y0, x1, y1 = m.getbbox()
    return ImageChops.offset(m, round(cx*S-(x0+x1)/2), round(cy*S-(y0+y1)/2))

def guardar(nombre, base, blanco, rojo=None):
    for m, color in ((blanco, (255, 255, 255)), (rojo, ROJO)):
        if m: base.paste(color, (0, 0), m.resize(base.size, Image.LANCZOS))
    base.save(SAL/f'{nombre}.jpg', quality=95, subsampling=0); return base

# ---------- dibujos ----------
def suv(h, ancho):
    """SUV genérica de costado, mirando a la derecha, sobre una grilla de 1000 de ancho."""
    k = ancho/1000; P = lambda ps: [(40+x*k, 100+y*k) for x, y in ps]
    m, d = mascara(h)
    d.polygon(esc(P(curva((28, 352), (18, 290), (20, 220), (40, 168)) + curva((40, 168), (62, 100), (78, 48), (118, 30))
        + curva((118, 30), (260, 8), (430, 8), (556, 26)) + curva((556, 26), (622, 40), (672, 100), (712, 146))
        + curva((712, 146), (810, 150), (920, 158), (958, 188)) + curva((958, 188), (984, 220), (984, 300), (974, 352)))), fill=255)
    linea(d, P([(198, -10), (477, -10)]), 16*k); d.polygon(esc(P([(190, -10), (215, -10), (215, 40), (190, 40)])), fill=255)   # barras de techo
    d.polygon(esc(P([(460, -10), (485, -10), (485, 40), (460, 40)])), fill=255)
    d.polygon(esc(P(curva((106, 158), (120, 108), (132, 84), (160, 78)) + curva((160, 78), (290, 62), (420, 62), (536, 76))
        + curva((536, 76), (576, 88), (610, 126), (630, 158)))), fill=0)
    for x in (236, 408): d.polygon(esc(P([(x, 40), (x+26, 40), (x+30, 170), (x+4, 170)])), fill=255)   # parantes
    d.polygon(esc(P([(905, 206), (990, 222), (990, 246), (925, 238)])), fill=0)                        # faro
    m = redondear(m, 5*k); d = ImageDraw.Draw(m)
    for x in (216, 786):
        (cx, cy), = P([(x, 340)]); disco(d, cx, cy, 114*k, 0); disco(d, cx, cy, 91*k); disco(d, cx, cy, 40*k, 0)
    return m

def letras(h, tam, grosor):
    """Monograma OB: las letras van juntas, separadas por un corte fino."""
    f = ImageFont.truetype('C:/Windows/Fonts/seguisb.ttf', tam*S); r = []
    for t in 'OB':
        m, d = mascara(h); d.text((W*S/2, h*S/2), t, font=f, fill=255, anchor='mm', stroke_width=grosor*S, stroke_fill=255); r.append(m)
    (a0, _, a1, _), (b0, _, b1, _) = (m.getbbox() for m in r); corte = round(tam*.05)*S
    return ImageChops.lighter(ImageChops.offset(r[0], b0-a1-corte, 0), r[1])

def barra(h, cy, ancho=220, alto=36):
    m, d = mascara(h); caja(d, W/2-ancho/2, cy-alto/2, W/2+ancho/2, cy+alto/2, alto/2); return m

def rayo(h):
    m, d = mascara(h); d.polygon(esc([(600, 700), (400, 1000), (525, 1000), (470, 1220), (690, 890), (555, 890)]), fill=255); return redondear(m, 9)

def volante(h):
    m, d = mascara(h); x, y, r = 540, 960, 215
    disco(d, x, y, r); disco(d, x, y, r-46, 0)
    for a in (180, 0, 90): d.line(esc([(x, y), (x+math.cos(math.radians(a))*(r-20), y+math.sin(math.radians(a))*(r-20))]), fill=255, width=50*S)
    disco(d, x, y, 72); disco(d, x, y, 26, 0); return m

def llave(h):
    m, d = mascara(h); y = 960
    disco(d, 400, y, 122); disco(d, 372, y, 44, 0)
    caja(d, 490, y-30, 830, y+30, 14); caja(d, 700, y, 746, y+92, 10); caja(d, 784, y, 830, y+112, 10)
    return m.rotate(45, Image.BICUBIC, center=(W*S/2, y*S))

def globo(h):
    m, d = mascara(h); caja(d, 310, 780, 770, 1100, 84)
    d.polygon(esc([(400, 1060), (400, 1190), (530, 1080)]), fill=255); m = redondear(m, 8); d = ImageDraw.Draw(m)
    for x in (430, 540, 650): disco(d, x, 940, 31, 0)
    return m

# ---------- piezas ----------
def foto_a():                               # monograma con barra roja
    return guardar('foto-A', fondo(GRAFITO, W), centrar(letras(W, 500, 12), 540, 490), barra(W, 775, 420, 66))

def foto_b():                               # silueta de SUV sobre rojo
    return guardar('foto-B', fondo(FONDO_ROJO, W), centrar(suv(W, 720), 540, 540))

def foto_c():                               # monograma bajo el perfil de un auto
    m, d = mascara(W)
    perfil = (curva((196, 560), (204, 470), (232, 300), (330, 290)) + curva((330, 290), (420, 276), (500, 276), (570, 290))
        + curva((570, 290), (650, 306), (690, 400), (738, 432)) + curva((738, 432), (850, 446), (884, 480), (884, 560)))
    linea(d, [(540+(x-540)*.93, 560+(y-560)*.93) for x, y in perfil], 54)
    return guardar('foto-C', fondo(GRAFITO, W), centrar(letras(W, 370, 12), 540, 654), m)

def destacado(nombre, icono):               # mismo sistema: ícono blanco y barra roja abajo
    h = 1920; return guardar('destacado-'+nombre, fondo(GRAFITO, h), centrar(icono, 540, 910), barra(h, 1240))

def circulo(im, n):                         # recorte como lo muestra Instagram
    w, h = im.size; im = im.crop((0, (h-w)//2, w, (h+w)//2)).resize((n, n), Image.LANCZOS)
    m = Image.new('L', (n*8, n*8)); ImageDraw.Draw(m).ellipse([0, 0, n*8-1, n*8-1], fill=255); return im, m.resize((n, n), Image.LANCZOS)

def muestra(fotos, dest):                   # mitad de arriba en blanco, mitad de abajo en negro
    alto = 680; hoja = Image.new('RGB', (1160, alto*2), 'white'); hoja.paste('black', (0, alto, 1160, alto*2))
    def poner(im, n, x, y): c, m = circulo(im, n); hoja.paste(c, (x, y), m)
    for y in (0, alto):
        for i, im in enumerate(fotos):
            x = 30+i*380; poner(im, 320, x, y+20); poner(im, 110, x+50, y+360); poner(im, 40, x+210, y+395)
        for i, im in enumerate(dest): poner(im, 150, 45+i*230, y+505)
    hoja.save(SAL/'muestra.jpg', quality=95, subsampling=0)

if __name__ == '__main__':
    SAL.mkdir(exist_ok=True); h = 1920
    fotos = [foto_a(), foto_b(), foto_c()]
    dest = [destacado(n, m) for n, m in (('zs', suv(h, 660)), ('hibrido', rayo(h)), ('testdrive', volante(h)), ('entregas', llave(h)), ('consultas', globo(h)))]
    muestra(fotos, dest); print('Listo:', SAL)

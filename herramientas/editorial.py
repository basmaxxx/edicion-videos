"""Línea editorial: la estética de la cuenta. Imagen real con color corregido, tipografía con aire, dibujos de línea fina y movimientos lentos.
Cortes al pulso, sin sacudidas, sin destellos ni cajas de color. Opciones en README.md."""
import math, re, subprocess
from functools import lru_cache
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
W, H, FPS = 1080, 1920, 30
CLARO, TINTA, PAPEL, NOCHE, ROJO = (248, 244, 237), (30, 29, 31), (238, 233, 224), (25, 26, 30), (176, 22, 40)
X, ANCHO = 96, 880                                       # margen izquierdo y ancho seguro para textos
LOGO = '1-entrada/marca/logo-mg.png'
suave = lambda u: 1-(1-max(0., min(1., u)))**4            # entra decidido y se apoya despacio
vaiven = lambda u: (lambda v: v*v*(3-2*v))(max(0., min(1., u)))
SERIF, ITAL, SANS, FINA = 'GARA', 'GARAIT', 'seguisb', 'segoeuisl'

@lru_cache(64)
def letra(a, t): return ImageFont.truetype(f'C:/Windows/Fonts/{a}.ttf', t)

# ---------- imagen ----------
TONOS = {'calido': 'eq=saturation=.66:contrast=1.07:brightness=-.015,colorbalance=rs=-.02:bs=.03:rh=.03:bh=-.05,curves=all=0/.02 .25/.21 .75/.77 1/.96',
         'frio': 'eq=saturation=.42:contrast=1.08:brightness=-.01,colorbalance=rs=-.05:bs=.07:rh=-.02:bh=.03,curves=all=0/.02 .25/.21 .75/.76 1/.95',
         'mono': 'hue=s=0,eq=contrast=1.12,colorbalance=rh=.02:bh=-.03,curves=all=0/.03 .25/.20 .75/.77 1/.95',
         'natural': 'eq=saturation=.86:contrast=1.04,curves=all=0/.02 .5/.5 1/.97'}

@lru_cache(8)
def foto(ruta, tono, ff):
    im = Image.open(ruta); w, h = im.size
    b = subprocess.run([ff, '-v', 'error', '-i', str(ruta), '-vf', TONOS[tono], '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    return Image.frombytes('RGB', (w, h), b)

def recorte(im, cx, cy, an, w=W, h=H):
    """Encuadra: centro (0 a 1) y ancho visible (0 a 1 del total), con precisión menor al píxel para que el movimiento sea parejo."""
    iw, ih = im.size; vw = min(iw*an, ih*w/h); vh = vw*h/w; x = min(max(cx*iw-vw/2, 0), iw-vw); y = min(max(cy*ih-vh/2, 0), ih-vh)
    if vw > w*1.6: im = im.reduce(int(vw//w)) if vw//w > 1 else im; q = im.width/iw; x, y, vw, vh = x*q, y*q, vw*q, vh*q
    return im.transform((w, h), Image.AFFINE, (vw/w, 0, x, 0, vh/h, y), Image.BICUBIC)

def leer(e, n, raiz, ff):
    """Cuadros del clip o la foto, ya con color y movimiento."""
    w, h = e['_caja'][2:]; cam = e.get('camara', [.5, .5, 1, .5, .5, .93])
    if e.get('foto'):
        im = foto(raiz/e['foto'], e.get('tono', 'natural'), ff)
        for k in range(n): u = k/max(1, n-1); yield recorte(im, *(a+(b-a)*u for a, b in zip(cam[:3], cam[3:])), w, h)
        return
    fw, fh = e.get('_lee', (W, H)); cx = e.get('encuadre', .5); esc = e.get('aumento', 1)
    p = subprocess.Popen([ff, '-v', 'error', '-ss', str(e.get('desde', 0)), '-i', str(raiz/e['clip']), '-vf',
        f"setpts=PTS/{e.get('vel', 1)},fps={FPS},scale={round(W*esc/2)*2}:{round(H*esc/2)*2}:force_original_aspect_ratio=increase:flags=lanczos,crop={fw}:{fh}:(iw-ow)*{cx}:(ih-oh)*{e.get('altura', .5)},{TONOS[e.get('tono', 'calido')]}",
        '-frames:v', str(n), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE); im = None
    for k in range(n):
        b = p.stdout.read(fw*fh*3)
        if len(b) == fw*fh*3: im = Image.frombytes('RGB', (fw, fh), b)
        elif im is None: raise RuntimeError(f"{e['clip']}: no hay imagen desde el segundo {e.get('desde', 0)}")
        u = k/max(1, n-1); yield recorte(im, *(a+(b-a)*u for a, b in zip(cam[:3], cam[3:])), w, h)
    p.stdout.close(); p.wait()

@lru_cache(16)
def velo(pos, f, alto=0):
    """Sombra gradual detrás del texto: reemplaza a las cajas."""
    y = np.linspace(0, 1, H)[:, None]; x = np.linspace(0, 1, W)[None, :]
    s = {'abajo': np.clip((y-.38)/.36, 0, 1), 'arriba': np.clip((.62-y)/.4, 0, 1), 'centro': np.exp(-((y-.45)/.27)**2)}[pos]; s = s*s*(3-2*s)*f
    s = 1-(1-s)*(1-.55*np.clip((y-.74)/.2, 0, 1))*(1-.22*((x-.5)**2*2+(y-.5)**2*2)); return Image.fromarray((255*(1-s)*np.ones((H, W))).astype('uint8')).convert('RGB')

@lru_cache
def grano(j):
    g = np.random.default_rng(j).normal(8, 1.3, (H, W)).clip(0, 16).astype('uint8'); return Image.fromarray(g).convert('RGB')

@lru_cache
def papel(oscuro=False):
    c = np.array(NOCHE if oscuro else PAPEL, float); y, x = np.mgrid[0:H, 0:W]; r = np.hypot((x-W*.4)/W, (y-H*.35)/H); a = c*(1.10-.30*r)[..., None] if oscuro else c*(1.025-.075*r)[..., None]
    r = np.random.default_rng(3); f = np.asarray(Image.fromarray(r.normal(128, 40, (H//3, W//3)).clip(0, 255).astype('uint8')).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(1.2)), float)-128
    return Image.fromarray((a+f[..., None]*(.05 if oscuro else .11)).clip(0, 255).astype('uint8'))

# ---------- dibujo de línea ----------
def tinta(im, mascara, color, xy=(0, 0)): im.paste(color, (*xy, xy[0]+mascara.width, xy[1]+mascara.height), mascara)

def parcial(p, u):
    """Primeros u (0 a 1) del recorrido de una línea."""
    if u >= 1: return p
    d = [math.dist(a, b) for a, b in zip(p, p[1:])]; q = max(0, u)*sum(d); out = [p[0]]
    for a, b, l in zip(p, p[1:], d):
        if q >= l: out.append(b); q -= l
        else: out.append((a[0]+(b[0]-a[0])*q/max(l, 1e-6), a[1]+(b[1]-a[1])*q/max(l, 1e-6))); break
    return out

def lineas(trazos, w, h, grueso=True):
    """trazos: (puntos, avance, ancho, opacidad). Se dibuja al doble y se reduce, para que el borde sea limpio."""
    m = Image.new('L', (w*2, h*2)); 
    for p, u, an, al in sorted(trazos, key=lambda t: t[3]):
        if u > 0: q = [(x*2, y*2) for x, y in parcial(p, u)]; len(q) > 1 and ImageDraw.Draw(m).line(q, fill=int(255*al), width=round(an*2), joint='curve')
    return m.reduce(2)

@lru_cache
def vertices(raiz):
    """Esquinas del octógono medidas sobre el logo (en 0 a 1): cruce de las tangentes en las ocho direcciones."""
    a = np.asarray(Image.open(raiz/LOGO).getchannel('A')) > 128; y, x = np.nonzero(a); n = a.shape[0]; an = [k*math.pi/4 for k in range(8)]; x0, y0 = x.mean(), y.mean()
    d = [np.percentile((x-x0)*math.sin(q)-(y-y0)*math.cos(q), 99.97) for q in an]; out = []
    for i in range(8):
        j = (i+1) % 8; m = np.array([[math.sin(an[i]), -math.cos(an[i])], [math.sin(an[j]), -math.cos(an[j])]]); px, py = np.linalg.solve(m, [d[i], d[j]]); out.append(((px+x0)/n, (py+y0)/n))
    return [out[-1]]+out[:-1]+[out[-1]]                  # empieza arriba a la izquierda, en sentido horario

@lru_cache
def marca(raiz, t): return Image.open(raiz/LOGO).convert('RGBA').getchannel('A').resize((t, t), Image.LANCZOS)

@lru_cache
def contorno(raiz, t): m = marca(raiz, t); return ImageChops.subtract(m.filter(ImageFilter.MaxFilter(3)), m.filter(ImageFilter.MinFilter(3)))

@lru_cache
def lapiz(t): g = np.random.default_rng(5).normal(0, 1, (t//2, t//2)); return Image.fromarray(((.80+.16*g).clip(.35, 1)*255).astype('uint8')).resize((t, t), Image.BICUBIC)

def octogono(im, t, e, raiz):
    """El escudo trazado con regla y compás: guías, octógono, letras a lápiz y, al final, la tinta. 't' corre a lo largo de todo el video."""
    T = 800; x0, y0 = (W-T)//2, e.get('dibujo_y', 240); k = T; OCT = vertices(raiz); en = e.get('tinta_en'); seca = 1-.8*vaiven((t-en-.4)/1.2) if en else 1; ri = e.get('ritmo', 1); a = lambda d, l: vaiven((t*ri-d)/l); tr = []; c = T/2; g = []
    for i in range(121): z = i*math.pi/60-math.pi/2; g.append((c+T*.515*math.cos(z), c+T*.515*math.sin(z)))
    tr.append((g, a(-1.2, 2.4), 1.8, .42*seca)); tr += [([(-70, c), (T+70, c)], a(-1, 1.2), 1.6, .34*seca), ([(c, -70), (c, T+70)], a(-.8, 1.2), 1.6, .34*seca)]
    for j, (p, q) in enumerate(((OCT[0], OCT[4]), (OCT[1], OCT[5]), (OCT[2], OCT[6]), (OCT[3], OCT[7]))): v = lambda s, o: (c+(s[0]*k-c)*o, c+(s[1]*k-c)*o); tr.append(([v(p, 1.12), v(q, 1.12)], a(.2+j*.25, 1), 1.5, .28*seca))
    tr.append(([(x*k, y*k) for x, y in OCT], a(1.0, 3.2), 3.8, .95*seca)); pad = 90; tr = [([(x+pad, y+pad) for x, y in p], u, an, al) for p, u, an, al in tr]
    m = lineas(tr, T+2*pad, T+2*pad); m = ImageChops.multiply(m, lapiz(T+2*pad)); tinta(im, m, (52, 52, 60), (x0-pad, y0-pad))
    u = a(4.2, 3.0)
    if u > 0:                                            # letras: contorno a lápiz que avanza en diagonal
        yy, xx = np.mgrid[0:T, 0:T]; w = np.clip((u*2.3-(xx*1.25+yy*.75)/T)*9, 0, 1); m = Image.fromarray((np.asarray(contorno(raiz, T))*w*.9).astype('uint8')); tinta(im, m, (52, 52, 60), (x0, y0))
    if en is not None and t > en: u = vaiven((t-en)/1.3); yy = np.arange(T)[:, None]/T; w = np.clip((u*1.25-yy)*7, 0, 1); tinta(im, Image.fromarray((np.asarray(marca(raiz, T))*w).astype('uint8')), TINTA, (x0, y0))

def bez(p0, p1, p2, p3, n=40): return [tuple((1-s)**3*a+3*(1-s)**2*s*b+3*(1-s)*s*s*c+s**3*d for a, b, c, d in zip(p0, p1, p2, p3)) for s in (i/n for i in range(n+1))]

def gota(im, t, e, raiz):
    """Perfil del auto de récord: una gota acostada, de línea fina, con un reflejo que la recorre."""
    y = e.get('dibujo_y', 700); a = lambda d, l: vaiven((t-d+e.get('adelanto', 0))/l)
    lomo = bez((70, 118), (74, 34), (250, 14), (392, 12))+bez((392, 12), (610, 10), (800, 78), (1010, 128)); panza = bez((70, 118), (74, 156), (150, 164), (260, 164))+[(760, 164)]+bez((760, 164), (880, 164), (960, 148), (1010, 128))
    cab = bez((300, 14), (330, -30), (440, -34), (520, 20)); rue = lambda cx, r=43: [(cx+r*math.cos(z*math.pi/24), 140+r*math.sin(z*math.pi/24)) for z in range(-24, 25)]; piso = [(0, 184), (W, 184)]
    sep = [(150, 100), (420, 92), (760, 104), (960, 130)]; tr = [(lomo, a(0, 1.1), 3, .95), (panza, a(.1, 1.1), 3, .95), (cab, a(.6, .6), 2.4, .9), (rue(235), a(.7, .6), 2.2, .75), (rue(745), a(.8, .6), 2.2, .75), (sep, a(.8, .8), 1.3, .4), (piso, a(.2, 1.2), 1.2, .35)]
    tr = [([(x+(0 if p is piso else 0), v+60) for x, v in p], u, an, al) for p, u, an, al in tr]; m = lineas(tr, W, 280); tinta(im, m, CLARO, (0, y))
    s = (t*.42+e.get('fase', 0)) % 1.5-.2; b = np.exp(-((np.arange(W)/W-s)/.09)**2)[None, :]; luz = Image.fromarray((np.asarray(m)*b).astype('uint8')); halo = luz.filter(ImageFilter.GaussianBlur(14)).point(lambda v: min(255, v*4))
    tinta(im, halo.point(lambda v: int(v*.55)), (255, 206, 150), (0, y)); tinta(im, luz.filter(ImageFilter.MaxFilter(3)), (255, 246, 230), (0, y))

@lru_cache
def halo(r, c, nucleo=1):
    y, x = np.mgrid[-r:r, -r:r]; d = np.hypot(x, y)/r; a = np.clip(1-d, 0, 1)**2.6*.75+nucleo*np.exp(-(d*7)**2); return Image.fromarray((np.clip(a, 0, 1)[..., None]*np.array(c)).astype('uint8'))

def sumar(im, h, cx, cy, f):
    x, y = int(cx-h.width/2), int(cy-h.height/2); caja = (max(0, x), max(0, y), min(im.width, x+h.width), min(im.height, y+h.height))
    if caja[2] <= caja[0] or caja[3] <= caja[1]: return
    s = h.crop((caja[0]-x, caja[1]-y, caja[2]-x, caja[3]-y)).point(lambda v: int(v*f)); im.paste(ImageChops.screen(im.crop(caja), s), caja[:2])

def espejo(im, t, e, raiz):
    """Espejo retrovisor en la oscuridad: dos faros se acercan. Con 'azul', se enciende la baliza."""
    y = e.get('dibujo_y', 560); w, h = 860, 280; x0 = (W-w)//2; t = t+e.get('desde', 0); v = Image.new('RGB', (w, h), (10, 13, 20)); d = ImageDraw.Draw(v)
    for i in range(h): d.line((0, i, w, i), fill=tuple(int(a+(b-a)*(i/h)) for a, b in zip((34, 44, 62), (9, 11, 16))))
    d.polygon([(w*.5-26, 120), (w*.5+26, 120), (w*.5+420, h), (w*.5-420, h)], fill=(20, 23, 30)); hz = 120
    for s in (-1, 1):                                    # farolas que se alejan
        for j in range(7): z = ((j/7-t*.16) % 1); q = 1/(.18+3.2*(1-z)); px = w/2+s*150*q*1.0; py = hz-62*q; sumar(v, halo(max(8, int(26*q)), (255, 196, 120)), px, py, .8*min(1, 4*(1-z), 5*z))
    q = .25+.75*vaiven(t/e.get('llega', 5.5)); cx, cy = w/2+18*math.sin(t*.7), hz+22+92*q; an = 30+118*q
    d.ellipse((cx-an*1.42, cy-an*.92, cx+an*1.42, cy+an*.62), fill=(12, 13, 17)); d.rounded_rectangle((cx-an*1.0, cy-an*1.05, cx+an*1.0, cy), int(an*.4), fill=(12, 13, 17)); d.rounded_rectangle((cx-an*.82, cy-an*.95, cx+an*.82, cy-an*.42), int(an*.2), fill=(36, 42, 54))
    for s in (-1, 1): sumar(v, halo(int(60+150*q), (255, 238, 206)), cx+s*an, cy, 1); r = 5+11*q; d.ellipse((cx+s*an-r, cy-r, cx+s*an+r, cy+r), fill=(255, 250, 238))
    if e.get('azul'): b = .5+.5*math.cos((t-e.get('desde', 0))*math.tau*.9); sumar(v, halo(620, (40, 96, 235), 0), cx, cy-an*1.0, .25+.75*b); sumar(v, halo(60, (150, 190, 255), .4), cx, cy-an*1.08, .3+.7*b)
    m = Image.new('L', (w*2, h*2)); ImageDraw.Draw(m).rounded_rectangle((0, 0, w*2-1, h*2-1), 190, fill=255); m = m.reduce(2); borde = Image.new('L', (w+40, h+40)); 
    b2 = Image.new('L', ((w+36)*2, (h+36)*2)); ImageDraw.Draw(b2).rounded_rectangle((0, 0, (w+36)*2-1, (h+36)*2-1), 226, fill=255); b2 = b2.reduce(2); marco = Image.new('RGB', b2.size); g = np.linspace(0, 1, h+36)[:, None, None]
    marco = Image.fromarray(np.broadcast_to(np.array((64, 66, 74))*(1-g)**2+np.array((14, 15, 18)), (h+36, w+36, 3)).astype('uint8')); d = ImageDraw.Draw(im); d.rounded_rectangle((W//2-34, y-190, W//2+34, y), 20, fill=(18, 19, 22)); im.paste(marco, (x0-18, y-18), b2)
    g = np.linspace(-1, 1, w)[None, :]; brillo = Image.fromarray((np.clip(1-np.abs(np.linspace(-1, 1, w)[None, :]*1.0+np.linspace(-.3, .3, h)[:, None]+.55)*5, 0, 1)*20).astype('uint8')).convert('RGB'); im.paste(ImageChops.screen(v, brillo), (x0, y), m)

def capas(im, t, e, raiz):
    """Batería vista en capas: láminas finas que se separan."""
    y = e.get('dibujo_y', 520); u = suave(t/1.6); tr = []; n = 7
    for i in range(n):
        yy = 330+(i-(n-1)/2)*(26+46*u); p = [(190, yy+70), (560, yy-70), (900, yy-10), (530, yy+130), (190, yy+70)]; esp = 12
        medio = i % 2; tr += [(p, vaiven((t+.6-i*.09)/1.1), 3 if medio else 2, .95 if medio else .6), ([(190, yy+70), (190, yy+70+esp), (530, yy+130+esp), (900, yy-10+esp), (900, yy-10)], vaiven((t+.3-i*.09)/1.1), 1.4, .5)]
    m = lineas(tr, W, 700); tinta(im, m, CLARO if e.get('fondo') != 'papel' else TINTA, (0, y)); b = np.exp(-((np.arange(700)/700-(t*.3) % 1.3)/.07)**2)[:, None]; tinta(im, Image.fromarray((np.asarray(m)*b*.9).astype('uint8')), (222, 60, 74), (0, y))

def barras(im, t, e, raiz):
    y = e.get('dibujo_y', 820); mx = max(v for _, v in e['barras']); d = ImageDraw.Draw(im); col = TINTA if e['_oscuro'] else CLARO; g = (150, 143, 134)
    for i, (r, v) in enumerate(e['barras']):
        u = suave((t-.15-i*.35)/1.1); yy = y+i*190; fin = i == len(e['barras'])-1; c = ROJO if fin else g; a = int(ANCHO*v/mx*u)
        d.text((X, yy), r, font=letra(SANS, 34), fill=col, anchor='ls'); s = f'{int(v*min(1, u*1.02)):,}'.replace(',', '.'); d.text((X+ANCHO, yy), s, font=letra(SERIF, 76 if fin else 60), fill=col, anchor='rs'); d.rectangle((X, yy+26, X+ANCHO, yy+27), fill=tuple(int(q*.5+w*.5) for q, w in zip(g, PAPEL if e['_oscuro'] else NOCHE))); a > 2 and d.rectangle((X, yy+23, X+a, yy+30), fill=c)

def arco_c(cx, cy, r, a=0, b=360, n=48, ry=None): return [(cx+r*math.cos(math.radians(a+(b-a)*i/n)), cy+(ry or r)*math.sin(math.radians(a+(b-a)*i/n))) for i in range(n+1)]

def trazar(im, tr, alto, t, e):
    """Dibuja los trazos en tinta sobre papel, o en claro con un reflejo que los recorre si el fondo es noche."""
    y = e.get('dibujo_y', 420); m = lineas(tr, W, alto)
    if e['_oscuro']: tinta(im, ImageChops.multiply(m, lapiz(max(W, alto)).crop((0, 0, W, alto))), (46, 46, 54), (0, y)); return
    tinta(im, m, CLARO, (0, y)); s = (t*.42+e.get('fase', 0)) % 1.5-.2; b = np.exp(-((np.arange(W)/W-s)/.09)**2)[None, :]; luz = Image.fromarray((np.asarray(m)*b).astype('uint8'))
    tinta(im, luz.filter(ImageFilter.GaussianBlur(14)).point(lambda v: min(255, v*2)), (255, 206, 150), (0, y)); tinta(im, luz.filter(ImageFilter.MaxFilter(3)), (255, 246, 230), (0, y))

def av(t, e): return lambda d, l: vaiven((t-d+e.get('adelanto', 0))/l)

def rueda(cx, cy, r, a, d, rayos=0):
    out = [(arco_c(cx, cy, r, -90, 270), a(d, .8), 3, .95), (arco_c(cx, cy, r*.78, -90, 270), a(d+.1, .8), 1.8, .7), (arco_c(cx, cy, r*.16), a(d+.3, .4), 2, .8)]
    return out+[([(cx+r*.16*math.cos(z), cy+r*.16*math.sin(z)), (cx+r*.78*math.cos(z), cy+r*.78*math.sin(z))], a(d+.4+.02*i, .4), 1.1, .5) for i, z in enumerate(k*math.tau/max(1, rayos) for k in range(rayos))]

def fachada(im, t, e, raiz):
    """Frente de un garage inglés de los años 20."""
    a = av(t, e); x0, x1, base = 130, 950, 600; tr = [([(60, base), (1020, base)], a(0, .9), 2, .7), ([(x0, base), (x0, 150), (x1, 150), (x1, base)], a(.1, 1.3), 3, .95), ([(x0-22, 150), (x1+22, 150), (x1+22, 122), (x0-22, 122), (x0-22, 150)], a(.5, .9), 2.4, .85),
          ([(x0+60, 122), (330, 60), (750, 60), (x1-60, 122)], a(.7, .8), 2.2, .75), ([(180, 190), (900, 190), (900, 268), (180, 268), (180, 190)], a(.6, .9), 1.8, .7)]
    for i, cx in enumerate((300, 540, 780)):
        g = 92; tr += [([(cx-g, base), (cx-g, 400)]+arco_c(cx, 400, g, 180, 360, 30)+[(cx+g, base)], a(.6+i*.18, .9), 2.6, .9), ([(cx, 310), (cx, base)], a(1+i*.15, .5), 1.3, .5), ([(cx-g, 400), (cx+g, 400)], a(1+i*.15, .5), 1.3, .5)]
        tr += [([(cx+s*g*.5, 324), (cx+s*g*.5, base)], a(1.1+i*.15, .5), 1, .35) for s in (-1, 1)]
    trazar(im, tr, 640, t, e); f = letra(SERIF, 62); u = a(1.0, .8); y = e.get('dibujo_y', 420); s = 'MORRIS GARAGES'; w = sum(f.getlength(c)+7 for c in s)-7; x = 540-w/2; m = Image.new('L', (W, 100)); d = ImageDraw.Draw(m)
    for c in s: d.text((x, 72), c, font=f, fill=int(255*u), anchor='ls'); x += f.getlength(c)+7
    tinta(im, m, TINTA if e['_oscuro'] else CLARO, (0, y+178))

def trazos_clasico(a):
    piso = 420; r = 92; x1, x2, cy = 270, 800, piso-r; tr = [([(40, piso), (1040, piso)], a(0, .9), 1.6, .5)]+rueda(x1, cy, r, a, .3, 18)+rueda(x2, cy, r, a, .45, 18)
    capo = bez((214, 212), (300, 188), (430, 184), (536, 186)); cola = bez((536, 186), (560, 236), (620, 232), (664, 196))+bez((664, 196), (730, 170), (850, 206), (940, 306))
    tr += [([(196, 300), (196, 222)]+bez((196, 222), (198, 204), (210, 204), (214, 212))+capo+cola+[(700, 330), (372, 330)], a(.1, 1.6), 3, .95), ([(214, 212), (222, 316)], a(.7, .4), 2, .7), ([(372, 330), (222, 316)], a(.8, .4), 2, .7)]
    tr += [([(520, 186), (500, 104)], a(1, .4), 2.6, .9), ([(500, 104), (512, 100), (532, 186)], a(1.1, .4), 1.6, .7), (arco_c(604, 170, 40, 200, 330, 20, 46), a(1.1, .4), 2, .75)]
    tr += [(bez((150, 300), (170, 196), (330, 190), (392, 330))+[(690, 338)]+bez((690, 338), (710, 200), (880, 190), (914, 300)), a(.6, 1.2), 2.6, .9), (arco_c(176, 236, 24), a(1.0, .4), 2.2, .85)]
    tr += [([(260+i*26, 204), (268+i*26, 306)], a(.9+i*.03, .3), 1.1, .45) for i in range(8)]+[([(556, 216), (560, 330)], a(1.1, .3), 1.4, .6), ([(660, 214), (654, 330)], a(1.15, .3), 1.4, .6)]; return tr

def clasico(im, t, e, raiz):
    """Biplaza deportivo de los años 20, genérico."""
    trazar(im, trazos_clasico(av(t, e)), 470, t, e)

def roadster(im, t, e, raiz):
    """Descapotable de los años 60, genérico, de perfil."""
    a = av(t, e); piso = 330; r = 70; x1, x2, cy = 262, 806, piso-r
    arriba = bez((92, 236), (92, 176), (140, 160), (230, 148))+bez((230, 148), (330, 134), (440, 132), (520, 136))+[(700, 142)]+bez((700, 142), (820, 144), (930, 152), (986, 176))+[(992, 236)]
    abajo = [(92, 236), (104, 268), (172, 276)]+arco_c(x1, cy, 86, 175, 365, 26)+[(712, 284)]+arco_c(x2, cy, 86, 175, 365, 26)+[(972, 266), (992, 236)]
    tr = [([(30, piso), (1050, piso)], a(0, .9), 1.5, .45), (arriba, a(.1, 1.2), 3, .95), (abajo, a(.2, 1.3), 3, .95), ([(486, 134), (556, 62), (568, 64), (520, 136)], a(.9, .5), 2.4, .9), ([(560, 138), (566, 268)], a(1, .4), 1.4, .55), ([(700, 142), (694, 262), (566, 268)], a(1.1, .5), 1.4, .55),
          (bez((100, 210), (330, 192), (700, 194), (988, 206)), a(.9, .9), 1.4, .5), (arco_c(122, 200, 19, 0, 360, 30, 24), a(1, .4), 2, .8), (arco_c(640, 122, 26, 180, 330, 16, 32), a(1.1, .4), 1.8, .7), ([(660, 178), (684, 178)], a(1.2, .3), 2, .7), ([(56, 256), (108, 256)], a(1, .3), 3, .8), ([(966, 250), (1016, 250)], a(1, .3), 3, .8)]
    trazar(im, tr+rueda(x1, cy, r, a, .5, 16)+rueda(x2, cy, r, a, .6, 16), 380, t, e)

def reloj(im, t, e, raiz):
    """Velocímetro de aguja que sube y se verifica."""
    a = av(t, e); cx, cy, R = 540, 330, 290; tr = [(arco_c(cx, cy, R, -230, 130, 90), a(0, 1.1), 3, .95), (arco_c(cx, cy, R+22, -230, 130, 90), a(.1, 1.1), 1.4, .45)]
    for i in range(41): z = math.radians(-220+i*6.5); g = i % 5 == 0; q = R-(44 if g else 24); tr.append(([(cx+(R-10)*math.cos(z), cy+(R-10)*math.sin(z)), (cx+q*math.cos(z), cy+q*math.sin(z))], a(.3+i*.018, .3), 2.6 if g else 1.3, .9 if g else .5))
    u = vaiven((t-.4)/1.8); z = math.radians(-220+260*(.62*u+.012*math.sin(t*9)*u)); tr += [([(cx-46*math.cos(z), cy-46*math.sin(z)), (cx+(R-60)*math.cos(z), cy+(R-60)*math.sin(z))], 1, 4.5, .95), (arco_c(cx, cy, 20), 1, 3, .95)]; trazar(im, tr, 680, t, e)

def salar(im, t, e, raiz):
    """Salar infinito: horizonte, sierra lejana y una huella recta."""
    a = av(t, e); hz = 200; r = np.random.default_rng(9); xs = np.linspace(-20, 1100, 36); sierra = [(x, hz-14-70*abs(math.sin(x*.0065+.6))*(.6+.4*r.random())) for x in xs]; tr = [([(0, hz), (W, hz)], a(0, 1.1), 2, .8), (sierra, a(.2, 1.4), 1.8, .65)]
    for s in (-1, 1): tr.append(([(540+s*4, hz), (540+s*300, 590)], a(.5, 1.1), 2.4, .85))
    for k in range(9): z = ((k/9+t*.22) % 1)**2.4; tr.append(([(540, hz+z*390), (540, hz+min(1, z*1.16)*390)], a(.7, .5), 1.4+2.2*z, .75))
    for k in range(-6, 7): k and tr.append(([(540+k*70, hz+4), (540+k*380, 590)], a(.8, 1.2), 1, .18))
    for k in range(6): z = ((k/6+t*.22) % 1)**2.4; tr.append(([(0, hz+z*390), (W, hz+z*390)], a(.9, .6), 1, .20))
    trazar(im, tr, 660, t, e)

DIBUJOS = {'fachada': fachada, 'clasico': clasico, 'roadster': roadster, 'reloj': reloj, 'salar': salar, 'octogono': octogono, 'gota': gota, 'espejo': espejo, 'capas': capas, 'barras': barras}
import dibujos; DIBUJOS.update(dibujos.NUEVOS)        # al final: dibujos.py usa las funciones de arriba
SEGUIDOS = ('octogono',)                                 # estos no vuelven a empezar en cada escena

# ---------- texto ----------
def ancho(s, t):
    return sum(letra(ITAL if i % 2 else SERIF, t).getlength(p) for i, p in enumerate(s.split('*')))

@lru_cache(64)
def renglon(s, t, col, sombra):
    """Un renglón con *cursivas*; devuelve la imagen y el alto que ocupa."""
    w = int(ancho(s, t))+60; h = int(t*1.32); im = Image.new('RGBA', (w, h), col+(0,)); m = Image.new('L', (w, h)); d = ImageDraw.Draw(m); x = 14
    for i, p in enumerate(s.split('*')): f = letra(ITAL if i % 2 else SERIF, t); d.text((x, int(t*.98)), p, font=f, fill=255, anchor='ls', stroke_width=0); x += f.getlength(p)
    im.putalpha(m); return con_sombra(im, m) if sombra else im

def con_sombra(im, m):
    s = m.filter(ImageFilter.GaussianBlur(12)).point(lambda v: int(v*.55)); b = Image.new('RGBA', im.size, (0, 0, 0, 0)); b.putalpha(s); return Image.alpha_composite(b, im)

@lru_cache(64)
def seguido(s, t, col, aire, f, sombra):
    """Texto chico con espacio entre letras."""
    ft = letra(f, t); w = int(sum(ft.getlength(c)+aire for c in s))+40; m = Image.new('L', (w, int(t*1.8))); d = ImageDraw.Draw(m); x = 14
    for c in s: d.text((x, int(t*1.25)), c, font=ft, fill=255, anchor='ls'); x += ft.getlength(c)+aire
    im = Image.new('RGBA', m.size, col+(0,)); im.putalpha(m); return con_sombra(im, m) if sombra else im

def bloques(e, k, n):
    """Lista de renglones: imagen, desplazamiento a la izquierda, alto, pulso de entrada."""
    col = TINTA if e['_oscuro'] else CLARO; so = not e['_oscuro'] and e['_imagen']; en = e.get('entra', 0); paso = e.get('paso', .22); out = []
    if e.get('etiqueta'): out.append((seguido(e['etiqueta'].upper(), 33, ROJO if e['_oscuro'] else (226, 214, 196), 7.5, SANS, so), 14, 70, en)); en += paso
    if e.get('dato'):
        s = e['dato']; t = e.get('dato_tam', 330); fin = e.get('cuenta')
        if fin: u = suave(k/(fin*e['_P'])) if k < fin*e['_P'] else 1; s = str(int(int(e['dato'])*u))
        while ancho(e['dato'], t) > ANCHO: t -= 6
        out.append((renglon(s, t, col, so), 14+int(t*.03), int(t*1.02), en if not fin else -9)); en += paso
    if e.get('titulo'):
        t = e.get('tam', 128); ls = e['titulo'].split('|')
        while max(ancho(l, t) for l in ls) > ANCHO: t -= 2
        for i, l in enumerate(ls): out.append((renglon(l, t, col, so), 14, int(t*1.0)+(26 if i == len(ls)-1 else 0), en+i*e.get('paso_titulo', paso))) 
        en += (len(ls)-1)*e.get('paso_titulo', paso)+paso
    if e.get('bajada'):
        out.append((None, 0, 12, 0))
        for i, l in enumerate(e['bajada'].split('|')): out.append((seguido(l, 46, col, .6, FINA, so), 14, 62, en+e.get('bajada_en', 0))); en += paso*.5
    if e.get('accion'): out.append((None, 0, 40, 0)); out.append(('linea', 0, 44, en+.2)); out.append((seguido(e['accion'], 46, col, .8, SANS, so), 14, 62, en+.35))
    return out

def textos(im, e, k, n, prim, P):
    bs = bloques(e, k, n); alto = sum(b[2] for b in bs); pos = e.get('pos', 'abajo'); y = {'abajo': 1385-alto, 'arriba': 300, 'centro': 860-alto/2}[pos]+e.get('dy', 0)
    sal = 1-vaiven((k-(n-8))/7) if e.get('_sale') == 'seguido' else 1; d = ImageDraw.Draw(im); col = TINTA if e['_oscuro'] else CLARO
    for b, dx, h, en in bs:
        if b is None: y += h; continue
        q = k-round(en*P); u = 1 if prim and en <= e.get('ya', 1.2) or en < 0 else suave(q/18)
        if q >= 0 or u == 1:
            if isinstance(b, str): w = int(150*u); d.rectangle((X, y+4, X+w, y+6), fill=ROJO if e['_oscuro'] else (214, 60, 70))
            else:
                a = min(1, u*1.25)*sal; baja = int((1-u)*b.height*.62); s = b.crop((0, 0, b.width, max(1, b.height-baja))) if baja else b    # sube desde detrás de un borde invisible
                if a < 1: s = s.copy(); s.putalpha(s.getchannel('A').point(lambda v: int(v*a)))
                im.paste(s, (X-dx, int(y+baja)), s)
        y += h
    if e.get('legal'):
        f = letra('segoeui', 30); a = vaiven((k+(99 if prim else 0))/12); c = (92, 88, 84) if e['_oscuro'] else (206, 203, 198); m = Image.new('L', (ANCHO+60, 130)); dm = ImageDraw.Draw(m)
        for j, l in enumerate(e['legal'].split('\n')): dm.text((10, 34+j*40), l, font=f, fill=int(255*a), anchor='ls')
        if e['_imagen']: im.paste((0, 0, 0), (X-10, 1420, X-10+m.width, 1550), m.filter(ImageFilter.GaussianBlur(6)).point(lambda v: int(v*.8)))
        im.paste(c, (X-10, 1420, X-10+m.width, 1550), m)

def cuadros(e, n, prim, P, raiz, ff):
    """Entrega los n cuadros de una escena."""
    e = dict(e); fondo = e.get('fondo', 'papel' if e.get('marco') else 'noche'); hay = bool(e.get('clip') or e.get('foto')); mar = e.get('marco'); e['_P'] = P
    e['_oscuro'] = fondo == 'papel' and (mar or not hay); e['_imagen'] = hay and not mar; e['_caja'] = mar or [0, 0, W, H]; fuente = leer(e, n, raiz, ff) if hay else None
    pos = e.get('pos', 'abajo'); f = e.get('velo', .78); dib = e.get('dibujo'); t0 = e.get('_t0', 0) if dib in SEGUIDOS else 0
    for k in range(n):
        t = k/FPS
        if hay and not mar: im = ImageChops.multiply(next(fuente), velo(pos, f))
        else: im = papel(fondo == 'noche').copy()
        if mar:                                          # la foto se descubre detrás de una ventana
            x, y, w, h = mar; s = next(fuente); u = 1 if prim or e.get('corte') == 'seguido' else suave(k/22); a = int(h*(1-u)); a < h and im.paste(s.crop((0, a, w, h)), (x, y+a))
        if e.get('azul_lateral'): b = .5-.5*math.cos(t*math.tau*.8); sumar(im, halo(1000, (30, 80, 230), 0), 1000 if int(t*.8) % 2 else 80, 760, .75*b)
        if dib: DIBUJOS[dib](im, t0+t+e.get('dibujo_desde', 0) if dib in SEGUIDOS else t, e, raiz)
        if e.get('firma'):
            u = suave((k-e.get('firma_en', 0)*P)/20); t1 = e.get('firma_tam', 170); m = marca(raiz, t1).point(lambda v: int(v*u)); tinta(im, m, TINTA if e['_oscuro'] else CLARO, (X, e.get('firma_y', 300)))
        textos(im, e, k, n, prim, P)
        im = ImageChops.add(im, grano(k % 6), 1, -8)
        c = 1
        if e.get('corte') == 'fundido' and not prim: c = vaiven((k+1)/9)
        if e.get('_sale') == 'fundido': c = min(c, .1+.9*vaiven((n-k)/8))
        if e.get('_ultima'): c = min(c, vaiven((n-k+2)/16))
        yield im.point(lambda v: int(v*c)) if c < 1 else im

TEXTOS = ('etiqueta', 'dato', 'unidad', 'titulo', 'bajada', 'accion')
def plano(e):
    ex = [x for it in e.get('items', []) for x in ([it] if isinstance(it, str) else it)]+[x for c in e.get('compara', []) for x in (c[0], c[2])]+[c[1] for c in e.get('cotas', [])]+[e.get('cota', '')]
    return ' '.join([re.sub(r'[*|]', lambda m: ' ' if m[0] == '|' else '', e[c]) for c in TEXTOS if e.get(c)]+[x for x in ex if x])

"""Estilo dinámico: cortes al pulso de la música, texto que golpea palabra por palabra, zooms, sacudidas y barridos.
Lo usa editar.py cuando la receta dice "estilo": "dinamico". Opciones en README.md."""
import math, re, subprocess, tempfile
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
import animacion, ritmo
W, H, FPS, PULSO = 1080, 1920, 30, 14            # 14 cuadros por pulso = 128,6 pulsos por minuto
ROJO, ROJO2, NEGRO, BLANCO = (222, 8, 36), (160, 0, 22), (14, 18, 25), (255, 255, 255)
LOGO = '1-entrada/marca/logo-mg.png'
sale = lambda x: 1-(1-max(0, min(1, x)))**3

def limpio(s): return re.sub(r'[*|_ ]+', ' ', s or '').strip()

def pulso_de(c): return ritmo.PULSOS[c['genero']] if c.get('genero') else c.get('pulso', 14)     # cuadros por pulso: depende de la música

def normalizar(c):
    """Agrega a cada escena su duración y sus textos planos, para el control de calidad y el guion."""
    import editorial, estilos
    leer = {'dinamico': lambda e: limpio(e.get('texto')), 'editorial': editorial.plano}.get(c['estilo'], estilos.plano)
    es = [{**e, 'dur': e['pulsos']*pulso_de(c)/FPS, 'texto': leer(e)} for e in c['escenas']]
    return {**c, 'escenas': es}

@lru_cache
def fuente(t, corte='Bold Condensed'):
    f = ImageFont.truetype('C:/Windows/Fonts/bahnschrift.ttf', t); f.set_variation_by_name(corte); return f

# ---------- fondos ----------
@lru_cache
def degrade(a, b):
    y = np.linspace(0, 1, H)[:, None, None]; return Image.fromarray(np.broadcast_to(np.array(a)*(1-y)+np.array(b)*y, (H, W, 3)).astype('uint8'))

@lru_cache
def vineta(f):
    y, x = np.mgrid[0:H, 0:W]; r = np.hypot((x-W/2)/(W*.75), (y-H*.45)/(H*.62)); return Image.fromarray((255*np.clip(1-f*.55-f*.6*r**2, 0, 1)).astype('uint8')).convert('RGB')

def f_ruta(t, e):
    """Ruta en perspectiva a toda velocidad, dibujada."""
    im = degrade((10, 13, 19), (34, 42, 54)).copy(); d = ImageDraw.Draw(im); hz, cx = 860, W/2; v = e.get('vel', 1)*(1+t*1.2); z0 = t*v*7
    for k in range(9, 0, -1): d.ellipse((cx-k*75, hz-k*26, cx+k*75, hz+k*26), fill=tuple(int(a+(b-a)*(1-k/9)**1.6*.75) for a, b in zip((12, 15, 22), ROJO)))
    d.rectangle((0, hz, W, H), fill=(19, 23, 30)); P = lambda x, z: (cx+x/z, hz+620/z)
    d.polygon([P(-560, 40), P(560, 40), P(560, .5), P(-560, .5)], fill=(36, 41, 50))
    for k in range(60):                                  # líneas, bordes y postes que pasan
        a = k*.8-(z0 % .8)+.45; b = a+.38
        if a < .45: continue
        d.polygon([P(-14, b), P(14, b), P(14, a), P(-14, a)], fill=BLANCO)
        for s in (-1, 1): d.polygon([P(s*500, b), P(s*530, b), P(s*530, a), P(s*500, a)], fill=ROJO if k % 2 else (235, 238, 242))
    for k in range(26):                                  # estelas de luz
        r = (k*.618) % 1; z = 6*(1-((t*v*1.3+r*3) % 1))+.35; s = -1 if k % 2 else 1; x = s*(640+900*r); y = hz-(120+900*((k*.37) % 1))/z
        xa, xb = cx+x/z, cx+x/(z*.72); yb = hz-(hz-y)/.72; d.line((xa, y, xb, yb), fill=(255, 90, 90) if k % 3 else (225, 232, 240), width=max(2, int(9/z)))
    return im

def f_rojo(t, e):
    im = degrade(ROJO, ROJO2).copy(); d = ImageDraw.Draw(im)
    for k in range(-3, 9): y = k*300+(t*620) % 300; d.polygon([(0, y+260), (W/2, y), (W, y+260), (W, y+360), (W/2, y+100), (0, y+360)], fill=(196, 4, 30))
    return im

def f_oscuro(t, e):
    im = degrade((12, 15, 21), (30, 37, 48)).copy(); d = ImageDraw.Draw(im); cx, cy = W/2, 860
    for k in range(44):                                  # líneas de velocidad desde el centro
        a = k*2.39996; r = 330+((t*1500+k*197) % 1300); l = 60+r*.28; c, s = math.cos(a), math.sin(a)
        d.line((cx+c*r, cy+s*r, cx+c*(r+l), cy+s*(r+l)), fill=(120, 14, 30) if k % 3 else (74, 86, 102), width=3+int(r/260))
    return im

CX, CY, RT = 540, 830, 420                        # centro y radio del reloj de nafta
def en_reloj(p, r): a = math.radians(196-212*p); return CX+r*math.cos(a), CY-r*math.sin(a)      # p: 0 vacío, 1 lleno

def brillo(capa, r): return ImageChops.screen(capa.filter(ImageFilter.GaussianBlur(r)), capa)

@lru_cache
def surtidor(color):
    s = 4; im = Image.new('RGBA', (150*s, 150*s)); d = ImageDraw.Draw(im); R = lambda *v: tuple(x*s for x in v)
    d.rounded_rectangle(R(22, 14, 92, 128), 10*s, fill=color); d.rectangle(R(12, 122, 102, 136), fill=color); d.rounded_rectangle(R(35, 28, 79, 62), 5*s, fill=(20, 8, 12))
    d.line([R(92, 72), R(108, 72), R(108, 112), R(126, 112), R(126, 52), R(108, 32)], fill=color, width=9*s, joint='curve'); return im.resize((150, 150), Image.LANCZOS)

@lru_cache
def reloj():
    """Reloj de nafta genérico, visto de cerca."""
    s = 2; im = Image.new('RGB', (W*s, 1300*s)); d = ImageDraw.Draw(im); P = lambda p, r: tuple(v*s for v in en_reloj(p, r))
    for k in range(121):
        p = k/120; c = ROJO if p < .17 else (232, 238, 245); d.line([P(p, RT), P(p+1/120, RT)], fill=c, width=(26 if p < .17 else 10)*s)
    for k in range(17):
        p = k/16; g = k % 4 == 0; d.line([P(p, RT-(92 if g else 52)), P(p, RT-14)], fill=(255, 60, 74) if p < .17 else (240, 244, 248), width=(16 if g else 7)*s)
    f = fuente(130*s)
    for t, p, c in (('E', .035, (255, 60, 74)), ('F', .965, (240, 244, 248))): d.text(P(p, RT-165), t, font=f, fill=c, anchor='mm')
    return brillo(im.resize((W, 1300), Image.LANCZOS), 16)

def f_tanque(t, e):
    """La aguja cae de lleno a vacío, pega contra el tope y se enciende la reserva."""
    cae = e.get('cae', .93); u = t/cae; q = t-cae
    p = .80-.80*u**1.5 if u < 1 else .07*abs(math.sin(q*17))*math.exp(-q*7); luz = 0 if q < 0 else .45+.55*math.cos(q*math.tau/(PULSO/FPS))**2
    im = degrade((9, 11, 16), (24, 29, 38)).copy(); rojo = Image.new('RGB', (W, H), (196, 6, 32)); im = Image.composite(rojo, im, resplandor().point(lambda v: int(min(255, v*(.8+.6*luz if q >= 0 else .75+.35*u)))))
    capa = Image.new('RGB', (W, 1300)); d = ImageDraw.Draw(capa); v = 0 if u >= 1 else .09+.14*u
    for j in range(7, -1, -1):                           # estela de la aguja mientras cae
        pj = min(.97, p+v*j/7)
        if j and not v: continue
        a = 1 if j == 0 else .30*(1-j/8); c = tuple(int(x*a) for x in (255, 44, 60)); x, y = en_reloj(pj, RT-60); n = math.hypot(x-CX, y-CY); ox, oy = -(y-CY)/n*17, (x-CX)/n*17
        d.polygon([(CX+ox, CY+oy), (CX-ox, CY-oy), (x-ox*.25, y-oy*.25), (x+ox*.25, y+oy*.25)], fill=c)
    alto = ImageChops.screen(reloj(), brillo(capa, 14)); im.paste(ImageChops.screen(im.crop((0, 0, W, 1300)), alto), (0, 0))
    d = ImageDraw.Draw(im); d.ellipse((CX-62, CY-62, CX+62, CY+62), fill=(16, 19, 26), outline=(210, 218, 228), width=7)
    ic = surtidor((255, 176, 32) if q >= 0 else (78, 86, 98)); z = 1+.35*luz if q >= 0 else 1; pegar(im, ic, CX+8, CY-190, z); return im

@lru_cache
def resplandor():
    y, x = np.mgrid[0:H, 0:W]; return Image.fromarray((255*np.clip(1-np.hypot((x-CX)/780, (y-CY)/900), 0, 1)**1.3).astype('uint8'))

def f_segundos(t, e):
    """Cronómetro que descuenta de 'desde' a 0 en 'cae' segundos y se enciende."""
    n0, cae = e.get('desde', 75), e.get('cae', .6); u = min(1, t/cae); q = t-cae; luz = 0 if q < 0 else .4+.6*math.exp(-q*3)
    im = Image.composite(Image.new('RGB', (W, H), (205, 6, 32)), degrade((9, 11, 16), (24, 29, 38)), resplandor().point(lambda v: min(255, int(v*(.75+.35*u+.5*luz)))))
    capa = Image.new('RGB', (W, 1300)); d = ImageDraw.Draw(capa); k0 = int(n0*(1-u))
    for k in range(n0):
        a = math.tau*k/n0-math.pi/2; on = k < k0 or q >= 0; r0 = RT-(70 if k % 5 == 0 else 46); c, s = math.cos(a), math.sin(a); col = (255, 255, 255) if on else (92, 22, 34)
        if q >= 0: col = (255, 196, 60)
        d.line((CX+c*r0, 750+s*r0, CX+c*(RT+8), 750+s*(RT+8)), fill=col, width=15 if k % 5 == 0 else 9)
    im.paste(ImageChops.screen(im.crop((0, 0, W, 1300)), brillo(capa, 12)), (0, 0)); d = ImageDraw.Draw(im)
    if q < 0: d.text((CX, 750), str(max(0, k0)), font=fuente(430), fill=BLANCO, anchor='mm')
    else: pegar(im, auto(), CX, 750, golpe(q*FPS)*1.02)
    return im

@lru_cache
def auto(ancho=560, color=BLANCO):
    """Silueta genérica de una SUV."""
    s = 4; k = ancho*s/600; im = Image.new('RGBA', (ancho*s, int(300*k))); d = ImageDraw.Draw(im); P = lambda *v: [(v[i]*k, v[i+1]*k) for i in range(0, len(v), 2)]
    d.polygon(P(18, 214, 22, 150, 52, 128, 104, 52, 150, 36, 330, 36, 384, 50, 446, 116, 548, 134, 578, 160, 584, 214), fill=color+(255,)); d.rounded_rectangle((18*k, 150*k, 584*k, 222*k), 16*k, fill=color+(255,))
    for v in (P(120, 118, 152, 64, 222, 60, 222, 118), P(238, 118, 238, 60, 326, 60, 366, 70, 408, 118)): d.polygon(v, fill=(0, 0, 0, 0))
    for x in (134, 462): d.ellipse(((x-64)*k, 158*k, (x+64)*k, 286*k), fill=(0, 0, 0, 0)); d.ellipse(((x-50)*k, 172*k, (x+50)*k, 272*k), fill=color+(255,)); d.ellipse(((x-20)*k, 202*k, (x+20)*k, 242*k), fill=(0, 0, 0, 0))
    return im.resize((ancho, ancho//2), Image.LANCZOS)

def f_barras(t, e):
    """Dos columnas que crecen: e['barras'] = [[rótulo, valor], [rótulo, valor]]."""
    im = f_oscuro(t, e); d = ImageDraw.Draw(im); mx = max(v for _, v in e['barras']); piso = 1330
    for i, (rot, v) in enumerate(e['barras']):
        u = sale((t-.12-i*.47)/.55); x = 150+i*410; h = 640*v/mx*u
        if u <= 0: continue
        d.rectangle((x, piso-h, x+370, piso), fill=ROJO if i else (92, 104, 120)); d.polygon([(x, piso-h), (x+26, piso-h-26), (x+396, piso-h-26), (x+370, piso-h)], fill=(255, 74, 92) if i else (128, 140, 156)); d.polygon([(x+370, piso-h), (x+396, piso-h-26), (x+396, piso-26), (x+370, piso)], fill=ROJO2 if i else (64, 74, 88))
        d.text((x+185, piso-h+(90 if h > 170 else -90)), miles(v*u), font=fuente(124), fill=BLANCO, anchor='mm'); d.text((x+185, piso+70), rot, font=fuente(104), fill=BLANCO, anchor='mm')
    return im

def flamear(im, t, amp=26):
    """Ondea una bandera: desplaza columnas y agrega luces y sombras."""
    a = np.asarray(im).astype('float32'); x = np.arange(W); f = x/W*2.4*np.pi-t*7; dy = (amp*np.sin(f)).astype(int); y = (np.arange(H)[:, None]+dy[None, :]).clip(0, H-1)
    return Image.fromarray((a[y, x[None, :]]*(1+.20*np.cos(f))[None, :, None]).clip(0, 255).astype('uint8'))

@lru_cache
def bandera(cual):
    im = Image.new('RGB', (W, H), (198, 11, 30)); d = ImageDraw.Draw(im)
    if cual == 'espana': d.rectangle((0, H*.25, W, H*.75), fill=(255, 196, 0))
    if cual == 'china':
        im.paste((222, 41, 16), (0, 0, W, H))
        def est(cx, cy, r, g=0): d.polygon([(cx+(r if k % 2 == 0 else r*.382)*math.sin(g+k*math.pi/5), cy-(r if k % 2 == 0 else r*.382)*math.cos(g+k*math.pi/5)) for k in range(10)], fill=(255, 222, 0))
        est(420, 1340, 175); [est(x, y, 60, g) for x, y, g in ((660, 1180, .5), (740, 1270, .2), (740, 1390, 0), (660, 1480, -.4))]
    if cual == 'inglesa':
        im.paste((1, 33, 105), (0, 0, W, H)); cx, cy = 540, 500; L = 1500
        for ang in (31, -31):
            c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
            for an, col in ((190, BLANCO), (70, (200, 16, 46))): d.line((cx-c*L, cy-s*L, cx+c*L, cy+s*L), fill=col, width=an)
        for an, col in ((300, BLANCO), (180, (200, 16, 46))): d.rectangle((cx-an/2, 0, cx+an/2, H), fill=col); d.rectangle((0, cy-an/2, W, cy+an/2), fill=col)
    return im

def f_espana(t, e): return flamear(bandera('espana'), t)
def f_china(t, e): return flamear(bandera('china'), t, 14)

@lru_cache
def corte_diagonal():
    m = Image.new('L', (W, H)); ImageDraw.Draw(m).polygon([(0, 0), (W, 0), (W, 780), (0, 1080)], fill=255); return m

def f_banderas(t, e):
    """Pantalla partida: bandera británica arriba, china abajo."""
    im = Image.composite(flamear(bandera('inglesa'), t, 14), flamear(bandera('china'), t+1, 14), corte_diagonal()); ImageDraw.Draw(im).line((-20, 1086, W+20, 774), fill=BLANCO, width=20); return im

def f_podio(t, e):
    """Tabla de posiciones que gira como tragamonedas; el primero queda con un signo de pregunta."""
    im = f_oscuro(t, e); d = ImageDraw.Draw(im); y0 = e.get('podio_y', 720)
    for i in range(5):
        u = sale((t-.05*i)/.3); y = y0+i*150; x = 90+(1-u)*900; pr = i == 0; b = .5+.5*math.cos(t*math.tau/(PULSO/FPS))
        d.rounded_rectangle((x, y, x+900, y+130), 20, fill=tuple(int(a+(c-a)*b) for a, c in zip(ROJO2, (246, 24, 54))) if pr else (44, 52, 65))
        d.text((x+80, y+66), f'{i+1}.º', font=fuente(96), fill=BLANCO if pr else (150, 162, 176), anchor='mm')
        if pr: d.text((x+520, y+66), '¿ ? ? ?', font=fuente(110), fill=BLANCO, anchor='mm')
        else: an = 430-60*i+120*math.sin(t*9+i*1.7); d.rounded_rectangle((x+190, y+44, x+190+an, y+86), 21, fill=(92, 104, 120))
    return im

def f_londres(t, e):
    """Londres de noche en siluetas, con la torre del reloj."""
    im = degrade((16, 14, 30), (150, 22, 44)).copy(); d = ImageDraw.Draw(im); d.ellipse((620, 760, 1040, 1180), fill=(255, 214, 170)); piso = 1560
    for capa, col, v in ((0, (70, 18, 40), 24), (1, (34, 14, 28), 60)):
        for k in range(16):
            x = k*150-(t*v) % 150-150*(capa % 2)*.4; h = 170+((k*73+capa*41) % 190)+capa*30; d.rectangle((x, piso-h, x+128, piso), fill=col)
            if capa:
                for j in range(3):
                    for i in range(3):
                        if (k*7+j*3+i) % 3: d.rectangle((x+20+i*34, piso-h+30+j*46, x+36+i*34, piso-h+54+j*46), fill=(255, 190, 90))
    x = 250-t*70; c = (16, 9, 18); d.rectangle((x, 900, x+190, piso), fill=c); d.rectangle((x-16, 880, x+206, 912), fill=c); d.rectangle((x-10, 640, x+200, 880), fill=c); d.polygon([(x-22, 640), (x+212, 640), (x+150, 520), (x+40, 520)], fill=c); d.rectangle((x+48, 450, x+142, 520), fill=c); d.polygon([(x+36, 452), (x+154, 452), (x+95, 270)], fill=c)
    cx, cy = x+95, 762; d.ellipse((cx-84, cy-84, cx+84, cy+84), fill=(255, 238, 200)); d.ellipse((cx-84, cy-84, cx+84, cy+84), outline=(190, 140, 70), width=8)
    for a, l, an in ((t*9, 66, 8), (t*.75+1, 44, 12)): d.line((cx, cy, cx+l*math.sin(a), cy-l*math.cos(a)), fill=c, width=an)
    d.rectangle((0, piso, W, H), fill=(12, 8, 16)); return im

def f_antiguo(t, e):
    """Papel viejo con rayos que giran y grano de película."""
    im = degrade((214, 178, 120), (150, 104, 58)).copy(); d = ImageDraw.Draw(im); n = 18
    for k in range(n): a = k*math.tau/n+t*.5; b = a+math.pi/n; d.polygon([(540, 800), (540+1900*math.cos(a), 800+1900*math.sin(a)), (540+1900*math.cos(b), 800+1900*math.sin(b))], fill=(196, 156, 98))
    g = np.random.default_rng(int(t*FPS)).normal(0, 13, (H//3, W//3)).repeat(3, 0).repeat(3, 1)[..., None]; im = Image.fromarray((np.asarray(im)+g).clip(0, 255).astype('uint8')); d = ImageDraw.Draw(im)
    for k in range(3): x = (k*397+int(t*12)*211) % W; d.line((x, 0, x+6, H), fill=(110, 74, 40), width=3)
    return ImageChops.multiply(im, vineta(.5))

def f_enchufe(t, e):
    """Un enchufe gigante busca dónde conectar y le cae la cruz en 'cae' segundos."""
    im = f_rojo(t*.5, e); d = ImageDraw.Draw(im); q = t-e.get('cae', .6); x = 700+(60*math.sin(t*16) if q < 0 else -40*sale(q*4)); y = 760
    d.line([(-60, y+330), (120, y+320), (220, y+120), (x-520, y)], fill=NEGRO, width=74, joint='curve'); d.rounded_rectangle((x-560, y-88, x-400, y+88), 40, fill=NEGRO); d.rounded_rectangle((x-440, y-210, x-40, y+210), 66, fill=(244, 247, 250)); d.rounded_rectangle((x-120, y-210, x-40, y+210), 40, fill=(206, 214, 224))
    for s in (-1, 1): d.rounded_rectangle((x-40, y+s*105-30, x+170, y+s*105+30), 16, fill=(196, 204, 214)); d.rectangle((x-40, y+s*105-30, x+150, y+s*105-12), fill=(236, 240, 245))
    if q >= 0:
        k = golpe(q*FPS); r = 250*k
        for c, an in ((NEGRO, 128), (BLANCO, 84)):
            for s in (-1, 1): d.line((x-190-r, y-s*r, x-190+r, y+s*r), fill=c, width=int(an*k))
    return im

FONDOS = {'ruta': f_ruta, 'rojo': f_rojo, 'oscuro': f_oscuro, 'tanque': f_tanque, 'segundos': f_segundos, 'barras': f_barras, 'espana': f_espana, 'china': f_china, 'banderas': f_banderas,
          'podio': f_podio, 'londres': f_londres, 'antiguo': f_antiguo, 'enchufe': f_enchufe}
CLAROS = ('rojo', 'espana', 'china', 'banderas', 'antiguo', 'enchufe', 'londres')     # en estos la caja del texto va negra

def fondos(e, n, raiz, ff):
    """Entrega los n cuadros de fondo de la escena."""
    if 'clip' in e:
        v = e.get('vel', 1); p = subprocess.Popen([ff, '-v', 'error', '-ss', str(e.get('desde', 0)), '-i', str(raiz/e['clip']), '-vf',
            f"setpts=PTS/{v},fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},eq=contrast=1.18:saturation=1.35:brightness={e.get('luz', .02)}",
            '-frames:v', str(n), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
        im = None
        for _ in range(n):
            b = p.stdout.read(W*H*3)
            if len(b) == W*H*3: im = Image.frombytes('RGB', (W, H), b)
            elif im is None: raise RuntimeError(f"{e['clip']}: no hay imagen desde el segundo {e.get('desde', 0)}")
            yield im
        p.stdout.close(); p.wait()
    elif 'animacion' in e:
        for k in range(n): yield animacion.dibujar(e['animacion'], k/FPS+e.get('desde', 0), n/FPS).convert('RGB')
    else:
        for k in range(n): yield FONDOS[e.get('fondo', 'oscuro')](k/FPS, e)

# ---------- textos ----------
@lru_cache(64)
def palabra(txt, tam, marca, fondo_rojo):
    """Una palabra lista para pegar; las marcadas con * van en una caja inclinada."""
    f = fuente(tam); m = int(tam*.16) if marca else 26; w = int(f.getlength(txt))+2*m; h = int(tam*1.5); base = int(tam*1.1)   # todas apoyan en la misma línea
    im = Image.new('RGBA', (w+30, h)); x = 15+m
    if marca:
        a, b = base-int(tam*(.98 if acento(txt) else .84)), base+int(tam*.14); k = int((b-a)*.10)
        ImageDraw.Draw(im).polygon([(15+k, a), (15+w, a), (15+w-k, b), (15, b)], fill=(NEGRO if fondo_rojo else ROJO)+(255,))
    else:                                                # sombra para que se lea sobre cualquier imagen
        s = Image.new('L', im.size); ImageDraw.Draw(s).text((x, base+6), txt, font=f, fill=190, anchor='ls'); im.putalpha(s.filter(ImageFilter.GaussianBlur(9)))
    ImageDraw.Draw(im).text((x, base), txt, font=f, fill=BLANCO, anchor='ls'); return im

def acento(s): return any(c in 'ÁÉÍÓÚÑ' for c in s)

def disponer(e):
    """Calcula tamaño, lugar y pulso de entrada de cada palabra. '|' separa renglones."""
    out = []; rojo = e.get('fondo') in CLAROS; tams = e.get('tam', 230); entra = e.get('entra', 0); ren = e['texto'].split('|')
    tams = tams if isinstance(tams, list) else [tams]*len(ren); filas = []
    for r, tam in zip(ren, tams):
        ps, dentro = [], False
        for p in re.findall(r'\*[^*]+\*|[^*\s]+', r): ps.append((p.strip('*').replace('_', ' '), p[0] == '*'))
        while True:                                      # achica el renglón hasta que entra en la zona segura
            f = fuente(tam); esp = tam*.24; an = [f.getlength(p)+(tam*.32 if m else 0) for p, m in ps]; tot = sum(an)+esp*(len(ps)-1)
            if tot <= 900: break
            tam -= 6
        caja = any(m for _, m in ps); ac = any(acento(p) for p, _ in ps)
        filas.append((ps, an, tot, esp, tam, tam*(.72+(.14 if caja else 0)+(.16 if ac else 0)), tam*(.14 if caja else 0)))   # alto sobre y bajo la línea base
    aire = 34; alto = sum(f[5]+f[6]+aire for f in filas)-aire; y = e.get('y', 860)-alto/2; k = 0
    for ps, an, tot, esp, tam, arriba, abajo in filas:
        x = W/2-tot/2; y += arriba                      # y queda en la línea base
        for (p, m), a in zip(ps, an): out.append((palabra(p, tam, m, rojo), x+a/2, y-tam*.35, entra+k*e.get('paso', .5))); x += a+esp; k += 1
        y += abajo+aire
    return out, y

def pegar(im, s, cx, cy, z=1, alfa=1, giro=0):
    if giro: s = s.rotate(giro, Image.BICUBIC, expand=True)
    if abs(z-1) > .002: s = s.resize((max(1, int(s.width*z)), max(1, int(s.height*z))), Image.BILINEAR)
    if alfa < 1: s = s.copy(); s.putalpha(s.getchannel('A').point(lambda v: int(v*alfa)))
    im.paste(s, (int(cx-s.width/2), int(cy-s.height/2)), s)

def golpe(q):
    """Escala de entrada: llega grande, se pasa un poco y se acomoda (q = cuadros desde la entrada)."""
    return 1+.75*(1-sale(q/4)) if q < 4 else 1-.05*math.sin(math.pi*(q-4)/5) if q < 9 else 1

def miles(n): return f'{int(n):,}'.replace(',', '.')

def correr(im, d, eje):
    """Desplaza la imagen rellenando con su reflejo, para que no se vea la costura."""
    a = np.asarray(im); N = a.shape[eje]; i = (np.arange(N)-d) % (2*N); return Image.fromarray(np.take(a, np.where(i >= N, 2*N-1-i, i), axis=eje))

def cuadro(im, e, k, n, ini, ctx):
    """Aplica cámara, textos y transiciones al cuadro k de la escena."""
    p = k/PULSO; tb = (k % PULSO)/FPS; ent = e.get('corte', 'zoom')
    z = 1.04+.05*k/n+.035*math.exp(-tb*11); dx = dy = 0; g = e.get('giro', 0)*(k/n-.5)
    if ent in ('zoom', 'golpe') and (ini or ent == 'golpe'): z += (.55 if ent == 'zoom' else .30)*math.exp(-k*.55)
    if e.get('acelera'): z += .5*(k/n)**3
    if ent == 'golpe' and ini: a = 34*math.exp(-k*.16); dx, dy = a*math.sin(k*2.6), a*math.cos(k*3.3)
    if e.get('sacude') is not None and p >= e['sacude']:  # sacudida en medio de la escena
        q = k-e['sacude']*PULSO; a = 30*math.exp(-q*.2); dx, dy = a*math.sin(q*2.7), a*math.cos(q*3.1); z += .10*sale(q/3)
    r = math.radians(g); c, s = math.cos(r)/z, math.sin(r)/z; cx, cy = W/2, H/2
    if 'clip' in e and e.get('oscurecer', .45): im = ImageChops.multiply(im, vineta(e.get('oscurecer', .45)))
    if abs(g): z = max(z, 1.0)*1.22; c, s = math.cos(r)/z, math.sin(r)/z      # sin esquinas vacías al girar
    im = im.transform((W, H), Image.AFFINE, (c, s, cx-c*(cx+dx)-s*(cy+dy), -s, c, cy+s*(cx+dx)-c*(cy+dy)), Image.BILINEAR)
    for lado, q in ((1, k), (-1, n-1-k)):                # barrido: entra desde el corte anterior y sale hacia el siguiente
        tipo = ent if lado == 1 else e.get('_sale')
        if tipo in ('latigo', 'latigo_v') and q < 4 and (ini or lado == -1):
            f = (1-q/4)**1.5; eje = 1 if tipo == 'latigo' else 0; im = correr(im, int(lado*f*(700 if eje else 1100)), eje)
            im = im.filter(ImageFilter.BoxBlur((int(150*f), 0) if eje else (0, int(190*f))))
    pulso = 1+.022*math.exp(-tb*12)
    if e.get('logo'):
        q = k-e.get('logo_entra', 0)*PULSO
        if q >= 0: L = ctx['logo']; t = e.get('logo_tam', 430); pegar(im, L.resize((t, t), Image.LANCZOS), W/2+dx, e.get('logo_y', 620)+dy, golpe(q)*pulso, min(1, (q+1)/3))
    fin = 0
    if e.get('texto'):
        ps, fin = ctx['texto']
        for sp, x, y, en in ps:
            q = k-round(en*PULSO)
            if not ini and k == 0 and en == 0: q = 9      # el gancho se lee desde el primer cuadro
            if ini == 0 and en == 0: q = max(q, 9)
            if q >= 0: pegar(im, sp, x+dx*.6, y+dy*.6, golpe(q)*pulso, min(1, (q+1)/3), (1-sale(q/5))*-5)
    d = ImageDraw.Draw(im)
    if e.get('contador'):
        a, b = ctx['cuenta']; u = min(1, (a+(b-a)*k/max(1, n-1))*1.05); km = e['contador']['a']*u**1.35; cy0 = 1235
        d.rounded_rectangle((130, cy0-118, 950, cy0+150), 38, fill=NEGRO); f = fuente(190, 'Bold SemiCondensed')
        m = miles(e['contador']['a']); ps = 104 if len(m) < 6 else 78; f = fuente(190 if ps > 100 else 160, 'Bold SemiCondensed')
        for j, ch in enumerate(miles(km).rjust(len(m))): d.text(((262 if ps > 100 else 212)+j*ps, cy0), ch, font=f, fill=BLANCO, anchor='mm')
        d.text((862, cy0+30), e['contador']['unidad'], font=fuente(88), fill=(255, 92, 104), anchor='mm')
        d.rounded_rectangle((180, cy0+104, 900, cy0+120), 8, fill=(60, 68, 80)); d.rounded_rectangle((180, cy0+104, 180+max(16, 720*u), cy0+120), 8, fill=ROJO)
    if e.get('chico'):
        q = k-round(e.get('chico_entra', .5)*PULSO); f = fuente(e.get('chico_tam', 66), 'SemiBold SemiCondensed')
        if q >= 0:
            for j, l in enumerate(e['chico'].split('\n')):
                x, y = W/2+(1-sale(q/6))*-260, e.get('chico_y', fin+70)+j*76; d.text((x+3, y+4), l, font=f, fill=(0, 0, 0), anchor='mm'); d.text((x, y), l, font=f, fill=BLANCO, anchor='mm')
    if e.get('boton'):
        q = k-round(e.get('boton_entra', 1)*PULSO)
        if q >= 0:
            f = fuente(74, 'Bold SemiCondensed'); w = int(f.getlength(e['boton']))+120; b = Image.new('RGBA', (w, 150)); bd = ImageDraw.Draw(b)
            bd.rounded_rectangle((0, 0, w-1, 149), 75, fill=NEGRO if e.get('fondo') in CLAROS else ROJO); bd.text((w/2, 75), e['boton'], font=f, fill=BLANCO, anchor='mm')
            pegar(im, b, W/2, e.get('boton_y', 1270), golpe(q)*(1+.05*math.exp(-tb*9)), min(1, (q+1)/3))
    if e.get('legal'):
        f = fuente(34, 'Regular'); ls = e['legal'].split('\n'); w = max(f.getlength(l) for l in ls)/2+26; caja = (int(W/2-w), 1424, int(W/2+w), 1424+len(ls)*42+14)
        z0 = im.crop(caja); m0 = Image.new('L', z0.size); ImageDraw.Draw(m0).rounded_rectangle((0, 0, z0.width-1, z0.height-1), 16, fill=165); im.paste(NEGRO, caja[:2], m0); d = ImageDraw.Draw(im)
        for j, l in enumerate(ls): d.text((W/2, 1452+j*42), l, font=f, fill=(240, 242, 245), anchor='mm', stroke_width=2, stroke_fill=(20, 22, 28))
    if ent == 'golpe' and ini and k < 4: im = Image.blend(im, Image.new('RGB', (W, H), BLANCO), (.7, .4, .2, .08)[k])     # un solo destello por golpe
    return im

def escena(a):
    global PULSO
    i, e, n, ini, cuenta, raiz, ff, tmp, estilo, PULSO = a; out = Path(tmp)/f'{i}.mp4'; ctx = {'cuenta': cuenta}
    if estilo == 'editorial':
        import editorial
        cuadros = editorial.cuadros(e, n, ini == 0, PULSO, raiz, ff)
    elif estilo != 'dinamico':
        import estilos
        cuadros = (estilos.ESTILOS[estilo](e, k, n, ini == 0, PULSO, raiz) for k in range(n))
    elif e.get('texto'): ctx['texto'] = disponer(e)
    if estilo == 'dinamico':
        if e.get('logo'): ctx['logo'] = Image.open(raiz/LOGO)
        cuadros = (cuadro(im, e, k, n, ini, ctx) for k, im in enumerate(fondos(e, n, raiz, ff)))
    p = subprocess.Popen([ff, '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264',
                          '-preset', 'veryfast', '-crf', '14', '-pix_fmt', 'yuv420p', str(out)], stdin=subprocess.PIPE)
    for im in cuadros: p.stdin.write(im.tobytes())
    p.stdin.close()
    if p.wait(): raise RuntimeError(f'FFmpeg falló en la escena {i}')
    return out

def producir(c, nombre, raiz, ff):
    es = [dict(e) for e in c['escenas']]; PUL, estilo = pulso_de(c), c['estilo']; seg = PUL/FPS; ini = [sum(e['pulsos'] for e in es[:i]) for i in range(len(es))]; tot = ini[-1]+es[-1]['pulsos']
    for a, b in zip(es, es[1:]): a['_sale'] = b.get('corte', 'zoom')
    ct = [i for i, e in enumerate(es) if e.get('contador')]; largo = sum(es[i]['pulsos'] for i in ct) or 1; ac = 0; cuentas = {}
    for i in ct: cuentas[i] = (ac/largo, (ac+es[i]['pulsos'])/largo); ac += es[i]['pulsos']
    for i, e in enumerate(es): e['_previos'] = [x['mensaje'] for x in es[:i] if x.get('mensaje')]; e['_t0'] = ini[i]*seg; e['_ultima'] = i == len(es)-1
    out = raiz/'4-para-aprobar'/f'{nombre}.mp4'; out.parent.mkdir(exist_ok=True); dur = tot*seg
    with tempfile.TemporaryDirectory() as tmp:
        with ProcessPoolExecutor(8) as ex: vs = list(ex.map(escena, [(i, e, round(e['pulsos']*PUL), ini[i], cuentas.get(i), raiz, ff, tmp, estilo, PUL) for i, e in enumerate(es)]))
        lista = Path(tmp)/'lista.txt'; lista.write_text(''.join(f"file '{v.as_posix()}'\n" for v in vs)); mus = raiz/c['musica'] if c.get('musica') else Path(tmp)/'ritmo.wav'
        if not c.get('musica'):
            ritmo.pista(mus, tot, seg, c.get('caida'), [p for p, e in zip(ini, es) if p and e.get('corte', 'nada' if estilo in ('chat', 'editorial') else 'zoom') not in ('golpe', 'nada', 'seguido', 'fundido')], [p for p, e in zip(ini, es) if e.get('corte') == 'golpe'],
                        [p+e['sacude'] for p, e in zip(ini, es) if e.get('fondo') in ('tanque', 'segundos') and 'sacude' in e], c.get('genero', 'electro'),
                        [p+x for p, e in zip(ini, es) for x in e.get('avisos', [0 if e['mensaje']['de'] == 'yo' or not p else e.get('escribe', .7)] if e.get('mensaje') else [])], c.get('variante', 0))
        ent = ['-f', 'concat', '-safe', '0', '-i', lista, '-i', mus]; fc = '[1:a]loudnorm=I=-14:TP=-1.5[a]'
        if c.get('voz'):
            ent += ['-i', raiz/c['voz']]
            fc = (f'[2:a]highpass=f=80,acompressor,apad,atrim=0:{dur},asplit[v1][v2];[1:a]volume=.7[m];[m][v1]sidechaincompress=threshold=0.03:ratio=8:release=300[m2];'
                  '[m2][v2]amix=normalize=0,loudnorm=I=-14:TP=-1.5[a]')
        subprocess.run([str(x) for x in (ff, '-v', 'error', '-y', *ent, '-filter_complex', fc, '-map', '0:v', '-map', '[a]', '-t', dur, '-c:v', 'libx264', *(['-preset', 'medium', '-crf', 18, '-maxrate', f'{int(68000/dur)}k', '-bufsize', f'{int(110000/dur)}k'] if estilo == 'editorial' else ['-preset', 'fast', '-crf', 18]),
                        '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-ar', 48000, '-b:a', '192k', '-movflags', '+faststart', out)], check=True)
    subprocess.run([ff, '-v', 'error', '-y', '-ss', str(c.get('portada', 1)), '-i', str(out), '-frames:v', '1', '-q:v', '2', str(out.with_suffix('.jpg'))], check=True)
    if c.get('copy'): out.with_suffix('.txt').write_text(c['copy'], encoding='utf-8')
    if any('guion' in e for e in es):
        out.with_name(nombre+'-guion.txt').write_text('\n'.join(f"{p*seg:4.1f}s  {e['guion']}" for p, e in zip(ini, es) if 'guion' in e), encoding='utf-8')
    print(out, f'{dur:.1f}s')

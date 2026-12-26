"""Estilos con identidad propia: arcade (videojuego), comic (historieta), noticiero y chat.
Cada función dibuja un cuadro entero: recibe la escena, el cuadro k de n, si es la primera escena y los cuadros por pulso. Opciones en README.md."""
import math, re
from functools import lru_cache
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
from dinamico import W, H, FPS, ROJO, NEGRO, BLANCO, LOGO, fuente, sale, golpe, miles, auto, degrade, pegar, flamear

@lru_cache(128)
def letra(archivo, t): return ImageFont.truetype(f'C:/Windows/Fonts/{archivo}.ttf', t)

@lru_cache(4)
def logo(raiz, t): return Image.open(raiz/LOGO).convert('RGBA').resize((t, t), Image.LANCZOS)

def legal(im, e, y=1452):
    if not e.get('legal'): return im
    d = ImageDraw.Draw(im); f = fuente(34, 'Regular'); ls = e['legal'].split('\n'); w = max(f.getlength(l) for l in ls)/2+26
    d.rounded_rectangle((W/2-w, y-28, W/2+w, y-14+len(ls)*42), 16, fill=(18, 20, 28))
    for j, l in enumerate(ls): d.text((W/2, y+j*42), l, font=f, fill=(240, 242, 245), anchor='mm')
    return im

# ---------- arcade: se dibuja en 270x480 y se agranda sin suavizar ----------
LW, LH = 270, 480
AMA, CEL, ROS = (255, 224, 64), (64, 232, 255), (255, 72, 168)

def pix(d, x, y, s, t, col, ancho=246, ancla='mm'):
    while True:
        f = fuente(t, 'Bold SemiCondensed')
        if f.getlength(s) <= ancho or t < 9: break
        t -= 1
    d.fontmode = '1'
    for dx, dy, c in ((2, 2, (20, 6, 40)), (0, 0, col)): d.text((x+dx, y+dy), s, font=f, fill=c, anchor=ancla)
    return t

def a_cielo(im, d, hz, t):
    cs = ((38, 14, 84), (74, 20, 110), (122, 28, 126), (186, 44, 122), (240, 86, 98), (255, 146, 84), (255, 196, 96))
    for i, c in enumerate(cs): d.rectangle((0, hz*i//7, LW, hz*(i+1)//7), fill=c)
    for i in range(40): x, y = (i*97) % LW, (i*53) % (hz//2); d.point((x, y), fill=BLANCO if (i+int(t*6)) % 5 else (120, 90, 160))

def a_sol(t, e):
    im = Image.new('RGB', (LW, LH)); d = ImageDraw.Draw(im); hz = 300; a_cielo(im, d, hz, t)
    for y in range(-66, 67):                                 # sol con franjas
        w = int(math.sqrt(66*66-y*y)); 
        if y < 0 or (y+int(t*10)) % 14 > y/11: u = (y+66)/132; d.line((135-w, 232+y, 135+w, 232+y), fill=(255, int(232-140*u), int(80+70*u)))
    d.rectangle((0, hz, LW, LH), fill=(24, 8, 48))
    for k in range(14): z = ((k/14+t*.9/2) % 1)**2.6; y = hz+int(z*180); d.line((0, y, LW, y), fill=ROS, width=1+(z > .4))
    for k in range(-9, 10): d.line((135+k*9, hz, 135+k*74, LH), fill=(190, 48, 170))
    return im

def a_pista(t, e):
    """Salar en perspectiva, con el auto de récord visto desde atrás."""
    im = Image.new('RGB', (LW, LH)); d = ImageDraw.Draw(im); hz = 218; a_cielo(im, d, hz, t); v = e.get('vel', 1)
    for col, s, alto in (((112, 62, 132), 9, 40), ((78, 36, 104), 20, 26)):
        p = [(0, hz)]+[(x, hz-int(alto*(.45+.55*abs(math.sin(x*.031+s+t*.05*s/9))))) for x in range(0, LW+9, 9)]+[(LW, hz)]; d.polygon(p, fill=col)
    y = np.arange(hz, LH); z = 60/(y-hz+3); fr = ((z*2.4+t*v*7) % 2 < 1); x = np.arange(LW)[None, :]; an = 22+(y-hz)*.42; dx = np.abs(x-135)
    a = np.where(fr[:, None, None], (246, 240, 250), (222, 212, 236)); pista = dx < an[:, None]; a = np.where(pista[..., None], np.where(fr[:, None, None], (92, 86, 112), (80, 74, 100)), a)
    borde = pista & (dx > an[:, None]*.9); a = np.where(borde[..., None], np.where(fr[:, None, None], (236, 30, 58), (255, 255, 255)), a); eje = (dx < an[:, None]*.03+.5) & fr[:, None]; a = np.where(eje[..., None], (255, 255, 255), a)
    im.paste(Image.fromarray(a.astype('uint8')), (0, hz)); d = ImageDraw.Draw(im)
    cx, cy = 135+int(5*math.sin(t*5)), e.get('auto_y', 398)+int(1.5*math.sin(t*40)); q = int(t*15) % 3
    for k in range(5): x0 = (k*61+17) % LW; yy = hz+40+((k*37+int(t*v*420)) % 220); d.line((x0, yy, x0+(x0-135)//9, yy+18), fill=BLANCO)
    d.ellipse((cx-54, cy+18, cx+54, cy+30), fill=(48, 40, 66))
    for s in (-1, 1): d.rectangle((cx+s*36-7, cy+8, cx+s*36+7, cy+25), fill=(22, 18, 30))
    d.ellipse((cx-50, cy-20, cx+50, cy+22), fill=(150, 6, 30)); d.ellipse((cx-50, cy-24, cx+50, cy+16), fill=(226, 18, 48)); d.ellipse((cx-40, cy-22, cx+18, cy-6), fill=(255, 96, 112))
    d.ellipse((cx-17, cy-36, cx+17, cy-8), fill=(40, 50, 90)); d.ellipse((cx-13, cy-34, cx+8, cy-20), fill=CEL)
    for s in (-1, 1): d.ellipse((cx+s*15-6, cy-2, cx+s*15+6, cy+10), fill=(30, 24, 40)); d.polygon([(cx+s*15-5, cy+6), (cx+s*15+5, cy+6), (cx+s*15, cy+20+q*6)], fill=AMA); d.polygon([(cx+s*15-3, cy+6), (cx+s*15+3, cy+6), (cx+s*15, cy+12+q*4)], fill=BLANCO)
    return im

def arcade(e, k, n, prim, P, raiz):
    t = k/FPS; p = k/P; im = {'sol': a_sol, 'pista': a_pista}[e.get('fondo', 'sol')](t+e.get('desde', 0), e); d = ImageDraw.Draw(im); entra = lambda en: p >= en or prim and en == 0
    if e.get('fuegos'):
        for j in range(5):
            q = (t*1.1+j*.23) % 1; x0, y0 = 40+(j*83) % 200, 80+(j*47) % 110
            for a in range(12): r = 38*sale(q); c = (AMA, CEL, ROS, BLANCO)[(a+j) % 4]; x, y = x0+r*math.cos(a*math.pi/6), y0+r*math.sin(a*math.pi/6)+18*q*q; q < .8 and d.rectangle((x, y, x+2, y+2), fill=c)
    if e.get('hud'):
        a, b = e['hud']; u = min(1, k/max(1, n-4)); v = int(a+(b-a)*u); d.rectangle((12, 64, 258, 118), fill=(20, 8, 40)); d.rectangle((12, 64, 258, 118), outline=CEL, width=2)
        d.fontmode = '1'; d.text((22, 80), 'VELOCIDAD', font=fuente(15, 'Bold'), fill=CEL, anchor='lm'); d.text((250, 90), f'{v:03d}', font=fuente(46, 'Bold'), fill=AMA, anchor='rm'); d.text((22, 101), 'KM/H', font=fuente(15, 'Bold'), fill=BLANCO, anchor='lm')
        for j in range(10): d.rectangle((66+j*8, 95, 71+j*8, 107), fill=((90, 230, 110) if j < 5 else AMA if j < 8 else (255, 60, 80)) if j < v/42 else (54, 34, 84))
    if e.get('texto'):
        ls = e['texto'].split('|'); ts = e.get('tam', 36); ts = ts if isinstance(ts, list) else [ts]*len(ls); y = e.get('y', 190)-sum(ts)*1.12/2; cs = e.get('colores', ['blanco', 'amarillo', 'celeste'])
        for j, (l, tm) in enumerate(zip(ls, ts)):
            en = e.get('entra', 0)+j*e.get('paso', .5); y += tm*1.12
            if not entra(en): continue
            q = k-round(en*P); c = {'blanco': BLANCO, 'amarillo': AMA, 'celeste': CEL, 'rosa': ROS}[cs[j % len(cs)]]
            if e.get('titila') == j and int(p*2) % 2 and p > en+1: c = BLANCO if c != BLANCO else AMA
            sal = 0 if prim and en == 0 else int((1-sale(q/5))*-26); pix(d, 135, int(y-tm*.56)+sal, l, tm, c)
    if e.get('menu'):
        y0 = e.get('menu_y', 250); ok = e.get('menu_ok'); listo = p >= e.get('elige', 99); cur = ok if listo else int(p*2) % len(e['menu'])
        d.rectangle((20, y0-22, 250, y0+len(e['menu'])*36-10), fill=(20, 8, 40)); d.rectangle((20, y0-22, 250, y0+len(e['menu'])*36-10), outline=BLANCO, width=2)
        for j, o in enumerate(e['menu']):
            y = y0+j*36; s = j == cur
            if s and (not listo or int(p*4) % 2 == 0): d.rectangle((26, y-15, 244, y+15), fill=(30, 170, 80) if listo else ROS)
            pix(d, 58, y, o, 25, BLANCO, 180, 'lm'); s and d.polygon([(36, y-7), (36, y+7), (47, y)], fill=AMA)
    if e.get('tabla'):
        y0 = e.get('tabla_y', 210); d.rectangle((14, y0-20, 256, y0+len(e['tabla'])*44-18), fill=(20, 8, 40)); d.rectangle((14, y0-20, 256, y0+len(e['tabla'])*44-18), outline=AMA, width=2)
        for j, (a, b, c) in enumerate(e['tabla']):
            if not entra(j*e.get('tabla_paso', 1)): continue
            y = y0+4+j*44; pix(d, 24, y, a, 26, CEL, 60, 'lm'); pix(d, 88, y, b, 26, BLANCO, 78, 'lm'); pix(d, 248, y, c, 30, AMA, 80, 'rm')
    if e.get('boton') and p >= e.get('boton_entra', 1) and int(p*2) % 2 == 0 or e.get('boton') and p >= n/P-1.5: y = e.get('boton_y', 318); d.rectangle((30, y-17, 240, y+17), fill=ROJO); d.rectangle((30, y-17, 240, y+17), outline=BLANCO, width=2); pix(d, 135, y, e['boton'], 22, BLANCO, 200)
    if not prim and k < 5:                                   # interferencia al cambiar de pantalla
        a = np.asarray(im).copy(); r = np.random.default_rng(k)
        for y in range(0, LH, 12): a[y:y+12] = np.roll(a[y:y+12], int(r.normal(0, 26*(1-k/5))), axis=0+1)
        im = Image.fromarray(a)
    b = np.asarray(im.resize((W, H), Image.NEAREST)).astype('uint16'); b = b*rejilla()//256; im = Image.fromarray(b.astype('uint8'))
    if e.get('logo'): pegar(im, logo(raiz, 400), W/2, e.get('logo_y', 560), golpe(k))
    return legal(im, e)

@lru_cache
def rejilla():
    y, x = np.mgrid[0:H, 0:W]; r = np.hypot((x-W/2)/(W*.9), (y-H/2)/(H*.75)); return (256*np.clip(1.08-.32*r**2, 0, 1)*np.where(y % 4 == 3, .80, 1)).astype('uint16')[..., None]

# ---------- historieta: papel, tramas de puntos y contornos negros ----------
TINTA = (18, 14, 24)
@lru_cache(16)
def trama(a, b, giro=0):
    """Puntos de imprenta que crecen de arriba hacia abajo (al doble de tamaño)."""
    y, x = np.mgrid[0:H, 0:W].astype('float32'); c = 30; u, v = (x+y)/c, (x-y)/c; r = np.hypot(u-np.round(u), v-np.round(v)); lim = .10+.42*(y/H); m = np.clip((lim-r)*c/2+.5, 0, 1)[..., None]
    return Image.fromarray((np.array(a)*(1-m)+np.array(b)*m).astype('uint8')).resize((W*2, H*2), Image.BILINEAR)

class Lapiz:
    """Dibuja con contorno negro sobre un lienzo al doble de tamaño; (ox, oy) es el centro y z la escala."""
    def __init__(s, im, ox, oy, z=1): s.d, s.ox, s.oy, s.z = ImageDraw.Draw(im), ox, oy, z*2; s.ox *= 2; s.oy *= 2
    def p(s, v): return [(s.ox+v[i]*s.z, s.oy+v[i+1]*s.z) for i in range(0, len(v), 2)]
    def an(s, w): return max(1, int(w*s.z))
    def poli(s, col, *v, w=10): q = s.p(v); s.d.polygon(q, fill=col); w and s.d.line(q+q[:2], fill=TINTA, width=s.an(w), joint='curve')
    def linea(s, *v, col=TINTA, w=10): s.d.line(s.p(v), fill=col, width=s.an(w), joint='curve')
    def circ(s, x, y, r, col, w=10, ry=None): ry = ry or r; s.d.ellipse(s.p((x-r, y-ry, x+r, y+ry)), fill=col, outline=TINTA if w else None, width=s.an(w) if w else 0)
    def rect(s, x0, y0, x1, y1, col, r=0, w=10): s.d.rounded_rectangle(s.p((x0, y0, x1, y1)), s.an(r) if r else 0, fill=col, outline=TINTA if w else None, width=s.an(w) if w else 0)

def c_auto(q, x, y, col, t, baliza=False, rapido=True):
    """Coupé de historieta, genérico, visto de costado."""
    b = 5*math.sin(t*30); y += b; P = lambda *v: [c+(x if i % 2 == 0 else y) for i, c in enumerate(v)]
    if rapido:
        for j in range(5): L = 120+70*((j*7+int(t*10)*3) % 4); q.linea(x-300-L, y-70+j*34, x-300, y-70+j*34, w=8)
    if baliza: q.rect(x-52, y-206, x+12, y-160, (40, 130, 255) if int(t*5) % 2 else (190, 225, 255), 14)
    q.poli(col, *P(-280, 20, -286, -50, -210, -76, -120, -160, 40, -162, 140, -74, 262, -50, 290, -10, 286, 34, -276, 34)); q.poli((196, 236, 250), *P(-168, -78, -106, -142, -46, -144, -46, -78), w=8); q.poli((196, 236, 250), *P(-26, -78, -26, -144, 32, -144, 104, -78), w=8)
    q.linea(*P(-270, -20, 270, -20), w=5); q.circ(x+262, y-26, 17, (255, 240, 150), 7); q.rect(x-290, y-34, x-268, y-8, (230, 30, 50), 4, 6)
    for rx in (-176, 178):
        q.circ(x+rx, y+38-b*.6, 58, (44, 40, 52)); q.circ(x+rx, y+38-b*.6, 28, (226, 230, 236), 7); a = t*22
        q.linea(x+rx, y+38-b*.6, x+rx+24*math.cos(a), y+38-b*.6+24*math.sin(a), w=7)

def c_rayos(q, col, t, n=22, L=1900, cx=0, cy=0):
    for k in range(n): a = k*math.tau/n+t*.35; b = a+math.pi/n; q.poli(col, cx, cy, cx+L*math.cos(a), cy+L*math.sin(a), cx+L*math.cos(b), cy+L*math.sin(b), w=0)

def c_calle(q, t, col, fondo):
    for k in range(-1, 6): x = -620+((k*230-t*240) % 1380); h = 200+(k*67) % 150; q.rect(x, 130-h-60, x+190, 130, fondo, w=8); [q.rect(x+28+i*52, 130-h-30+j*62, x+58+i*52, 130-h+8+j*62, (255, 232, 120), w=5) for i in range(3) for j in range(2)]
    q.poli((120, 116, 132), -900, 130, 900, 130, 900, 900, -900, 900)
    for k in range(6): x = -800+((k*300-t*1500) % 1800); q.poli(BLANCO, x, 262, x+150, 262, x+140, 284, x-10, 284, w=0)

def c_persecucion(q, t, e): c_calle(q, t, None, (255, 150, 90)); c_auto(q, -40+30*math.sin(t*3), 120, (250, 210, 40), t)
def c_camuflado(q, t, e): c_calle(q, t, None, (150, 120, 220)); c_auto(q, -60+18*math.sin(t*4), 120, (238, 240, 244), t)
def c_descubierto(q, t, e): c_calle(q, t, None, (150, 120, 220)); c_auto(q, 40+18*math.sin(t*4), 120, (238, 240, 244), t, True)

def c_espejo(q, t, e):
    """El espejo retrovisor: algo se acerca."""
    c_rayos(q, (255, 128, 60), t); q.linea(0, -420, 0, -190, w=44); q.rect(-430, -220, 430, 170, (60, 56, 72), 90, 14); q.rect(-396, -188, 396, 138, (206, 236, 246), 66, 10)
    q.poli((130, 126, 144), -70, -70, 70, -70, 330, 132, -330, 132, w=6); z = .55+.45*min(1, t/1.2); y = 40; f = lambda v: v*z
    q.rect(f(-150), y+f(40), f(-96), y+f(92), (40, 36, 48), 6, 6); q.rect(f(96), y+f(40), f(150), y+f(92), (40, 36, 48), 6, 6)
    q.poli((238, 240, 244), f(-120), y-f(30), f(-84), y-f(112), f(84), y-f(112), f(120), y-f(30)); q.poli((90, 120, 150), f(-92), y-f(36), f(-68), y-f(94), f(68), y-f(94), f(92), y-f(36), w=6); q.rect(f(-164), y-f(34), f(164), y+f(66), (238, 240, 244), 22)
    for s in (-1, 1): q.circ(s*f(116), y+f(10), f(30), (255, 240, 120) if int(t*5) % 2 else (255, 250, 210), 8)
    q.rect(f(-66), y+f(-6), f(66), y+f(30), (70, 66, 82), 8, 6)

def c_cara(q, t, e):
    """Conductor asustado."""
    c_rayos(q, (255, 226, 70), t); j = 6*math.sin(t*34); q.circ(j, -20, 250, (255, 206, 160), 14); q.poli((90, 50, 30), j-262, -50, j-214, -214, j-60, -286, j+90, -290, j+226, -200, j+262, -50, j+180, -150, j-20, -176, j-190, -140)
    for s in (-1, 1): q.circ(j+s*96, -40, 74, BLANCO, 11); q.circ(j+s*96+12*math.sin(t*6), -34, 22, TINTA, 0); q.linea(j+s*50, -140, j+s*150, -164, w=16)
    q.circ(j, 116, 62, (150, 20, 40), 12, 76); q.circ(j, 150, 34, (255, 120, 130), 0, 28); y = -120+((t*260) % 220); q.poli((110, 200, 255), j+232, y-46, j+262, y+14, j+202, y+14, w=7)
    d = 6*math.cos(t*34); q.d.arc(q.p((-330, 230+d, 330, 890+d)), 180, 360, fill=TINTA, width=q.an(76)); q.d.arc(q.p((-318, 242+d, 318, 878+d)), 180, 360, fill=(80, 76, 94), width=q.an(50))
    for s in (-1, 1): q.circ(s*232, 318+d, 58, (255, 206, 160), 11)

def c_sirena(q, t, e):
    c_rayos(q, (40, 110, 240), t*4, 10); on = int(t*5) % 2; q.poli((60, 150, 255) if on else (24, 100, 220), -190, 150, -170, -60, -110, -170, 0, -206, 110, -170, 170, -60, 190, 150, w=16); q.poli((200, 232, 255), -120, 90, -108, -50, -70, -112, -40, -120, -66, 90, w=0); q.rect(-250, 150, 250, 236, (70, 66, 82), 20, 16)
    if e.get('tacha') and t > .3:
        for col, w in ((TINTA, 84), ((232, 20, 50), 54)): r = 270*golpe((t-.3)*FPS); q.linea(-r, -r*.82, r, r*.82+30, col=col, w=w); q.linea(-r, r*.82+30, r, -r*.82, col=col, w=w)

def c_londres(q, t, e):
    q.circ(240, -170, 150, (255, 244, 190), 10); c = (70, 52, 110)
    for k in range(9): x = -640+k*150; h = 120+(k*83) % 170; q.rect(x, 330-h, x+134, 700, c if k % 2 else (92, 70, 140), w=8); [q.rect(x+24+i*50, 356-h+j*56, x+52+i*50, 390-h+j*56, (255, 226, 110) if (i+j+k+int(t*2)) % 3 else (60, 44, 90), w=4) for i in range(2) for j in range(4)]
    q.rect(-270, -170, -90, 700, (226, 176, 100), w=12); q.poli((120, 86, 60), -290, -170, -70, -170, -180, -420); q.circ(-180, -70, 66, BLANCO, 11); a = t*3; q.linea(-180, -70, -180+46*math.sin(a), -70-46*math.cos(a), w=9); q.linea(-180, -70, -180+30*math.sin(a/6), -70-30*math.cos(a/6), w=11)

def c_flota(q, t, e):
    """Cantidad de autos que van apareciendo de a uno."""
    N = e.get('cantidad', 19)
    for i in range(N):
        u = t-i*.045
        if u < 0: continue
        z = .30*golpe(u*FPS); x = -318+(i % 4)*212+(212*(4-N % 4)/2 if i >= N-N % 4 and N % 4 else 0); y = -350+(i//4)*158; q2 = Lapiz.__new__(Lapiz); q2.d, q2.ox, q2.oy, q2.z = q.d, q.ox+x*q.z, q.oy+y*q.z, q.z*z; c_auto(q2, 0, 40, (238, 240, 244), t+i, False, False)

def c_liso(q, t, e): c_rayos(q, e.get('_rayo', (255, 214, 60)), t)
DIBUJOS = {'persecucion': (c_persecucion, (120, 214, 250), (70, 180, 236)), 'camuflado': (c_camuflado, (255, 224, 120), (255, 196, 60)), 'descubierto': (c_descubierto, (255, 110, 130), (240, 50, 80)), 'espejo': (c_espejo, (255, 170, 90), (255, 140, 60)), 'cara': (c_cara, (255, 240, 130), (255, 210, 50)),
           'sirena': (c_sirena, (20, 60, 170), (12, 40, 130)), 'londres': (c_londres, (255, 140, 170), (250, 90, 140)), 'flota': (c_flota, (120, 220, 200), (70, 190, 170)), 'liso': (c_liso, (255, 236, 130), (255, 190, 40))}
VINETAS = {1: [(40, 230, 1040, 230, 1040, 1500, 40, 1500)], 2: [(40, 230, 1040, 230, 1040, 800, 40, 910)], 3: [(40, 950, 1040, 840, 1040, 1500, 40, 1500)]}

def rotulo(im, s, cx, cy, tam, col, giro=-2, z=1, letra_='comicz', tinta=TINTA, ancho=900):
    """Cartel de historieta con uno o más renglones."""
    ls = s.split('|')
    while max(letra(letra_, tam).getlength(l) for l in ls) > ancho: tam -= 4
    f = letra(letra_, tam); w = int(max(f.getlength(l) for l in ls))+70; h = int(len(ls)*tam*1.16)+44; b = Image.new('RGBA', (w+24, h+24)); d = ImageDraw.Draw(b)
    d.rectangle((16, 16, w+23, h+23), fill=TINTA+(255,)); d.rectangle((4, 4, w+8, h+8), fill=col+(255,), outline=TINTA+(255,), width=9)
    for j, l in enumerate(ls): d.text((w/2+6, 28+tam*1.16*(j+.5)), l, font=f, fill=tinta, anchor='mm')
    pegar(im, b, cx, cy, z, 1, giro)

def estallido(im, s, cx, cy, tam, giro, z, t):
    f = letra('impact', tam); w, h = f.getlength(s)/2+110, tam*.62+100; c = 2; S = Image.new('RGBA', (int(w*3), int(h*3.4))); d = ImageDraw.Draw(S); mx, my = S.width/2, S.height/2; r = np.random.default_rng(5+int(t*6) % 2)
    for ex, col in ((1.0, TINTA), (.93, (255, 226, 40)), (.78, BLANCO)): r = np.random.default_rng(5+int(t*6) % 2); d.polygon([(mx+math.cos(a)*w*ex*v, my+math.sin(a)*h*ex*v) for a, v in ((i*math.pi/14, (1.36+.12*r.random()) if i % 2 == 0 else 1.0) for i in range(28))], fill=col+(255,))
    d.text((mx, my), s, font=f, fill=(232, 20, 50), anchor='mm', stroke_width=9, stroke_fill=TINTA); pegar(im, S, cx, cy, z, 1, giro)

ULTIMO = {}
def comic(e, k, n, prim, P, raiz):
    if k > 9 and k % 3: return ULTIMO['im']                  # se mueve de a 3 cuadros, como dibujado a mano
    ULTIMO['im'] = im = comic_cuadro(e, k, n, prim, P, raiz); return im

def comic_cuadro(e, k, n, prim, P, raiz):
    k0 = k; t = k0/FPS; p = k0/P; hoja = trama((250, 246, 236), (236, 226, 206)).copy(); c2 = e.get('vinetas', [1])
    for i, (v, nom) in enumerate(zip(c2, e['dibujos'])):
        en = i*e.get('paso', 1); q = k0-round(en*P)
        if q < 0: continue
        pol = VINETAS[v][0]; f, a, b = DIBUJOS[nom]; lz = trama(a, b).copy(); xs, ys = pol[::2], pol[1::2]; cy = (min(ys)+max(ys))/2; z = {1: 1.12, 2: .84, 3: .84}[v]*(1+.04*k/n); f(Lapiz(lz, W/2, cy+e.get('corre', {1: 60, 2: 40, 3: 30}[v]), z), max(0, t-en*P/FPS), e)
        m = Image.new('L', lz.size); of = 0 if prim and i == 0 else int((1-sale(q/6))*1300)*(1 if i % 2 else -1); pts = [((x+of)*2, y*2) for x, y in zip(xs, ys)]; ImageDraw.Draw(m).polygon(pts, fill=255)
        if of: lz = ImageChops.offset(lz, of*2, 0)
        hoja.paste(lz, (0, 0), m); ImageDraw.Draw(hoja).line(pts+pts[:2], fill=TINTA, width=26, joint='curve')
    im = hoja.reduce(2)
    if e.get('logo'): d = ImageDraw.Draw(im); r = 250*golpe(k0); y = e.get('logo_y', 560); d.ellipse((W/2-r-14, y-r-14, W/2+r+14, y+r+14), fill=TINTA); d.ellipse((W/2-r, y-r, W/2+r, y+r), fill=ROJO); pegar(im, logo(raiz, 350), W/2, y, golpe(k0))
    for r in e.get('rotulos', []):                           # [texto, x, y, tamaño, pulso de entrada, color]
        s, x, y, tam, en = r[:5]; q = k0-round(en*P); q = 9 if prim and en == 0 else q
        if q >= 0: col = {'amarillo': (255, 230, 70), 'blanco': BLANCO, 'rojo': (232, 20, 50), 'celeste': (150, 226, 255)}[r[5] if len(r) > 5 else 'amarillo']; rotulo(im, s, x, y, tam, col, -2 if len(s) % 2 else 2, golpe(q), tinta=BLANCO if col[1] < 60 else TINTA)
    if e.get('onoma'):
        s, x, y, tam, en = e['onoma']; q = k0-round(en*P)
        if q >= 0: estallido(im, s, x, y, tam, -9, golpe(q)*(1+.03*math.sin(t*20)), t)
    if e.get('boton') and p >= e.get('boton_entra', 1): rotulo(im, e['boton'], W/2, e.get('boton_y', 1290), 66, (232, 20, 50), 0, golpe(k0-round(e.get('boton_entra', 1)*P)), 'comicz', BLANCO)
    if not prim and k < 3: im = ImageChops.offset(im, int(26*math.sin(k*2.4)), int(20*math.cos(k*3)))
    return legal(im, e)

# ---------- noticiero ----------
AZ1, AZ2, AZ3 = (6, 16, 46), (14, 52, 128), (0, 116, 226)
@lru_cache
def n_puntos():
    r = np.random.default_rng(3); u = r.uniform(-1, 1, 900); a = r.uniform(0, math.tau, 900); return u, a

def n_mundo(im, cx, cy, R, t):
    """Globo de puntos que gira."""
    d = ImageDraw.Draw(im); d.ellipse((cx-R, cy-R, cx+R, cy+R), fill=(8, 34, 92), outline=(70, 160, 255), width=4)
    for i in range(1, 6): h = R*math.cos(i*math.pi/6); w = math.sqrt(R*R-h*h); d.arc((cx-w, cy-h-w*.18, cx+w, cy-h+w*.18), 0, 180, fill=(40, 110, 210), width=3)
    for i in range(6): a = (t*.9+i*math.pi/6) % math.pi; w = abs(R*math.cos(a)); d.arc((cx-w, cy-R, cx+w, cy+R), 90 if a < math.pi/2 else 270, 270 if a < math.pi/2 else 90, fill=(40, 110, 210), width=3)
    u, a = n_puntos(); z = np.sqrt(1-u*u)*np.sin(a+t*.9); x = np.sqrt(1-u*u)*np.cos(a+t*.9)
    for X, Y, Z in zip(x, u, z):
        if Z > 0: s = 2+4*Z; d.ellipse((cx+X*R*.97-s, cy+Y*R*.97-s, cx+X*R*.97+s, cy+Y*R*.97+s), fill=(int(90+90*Z), int(170+70*Z), 255))

@lru_cache(2)
def argentina():
    im = Image.new('RGB', (960, 640), BLANCO); d = ImageDraw.Draw(im); d.rectangle((0, 0, 960, 213), fill=(116, 172, 223)); d.rectangle((0, 427, 960, 640), fill=(116, 172, 223)); return im

@lru_cache(2)
def suv(): return auto(760, (20, 30, 56))

def n_pantalla(e, t, raiz):
    im = degrade((16, 60, 150), (6, 20, 60)).resize((960, 640)); d = ImageDraw.Draw(im); q = e.get('panel')
    if q == 'mundo': n_mundo(im, 480, 320, 280, t*1.6)
    if q == 'argentina':
        a = np.asarray(argentina()).astype('float32'); f = np.arange(960)/960*7-t*6; im = Image.fromarray((a*(1+.09*np.cos(f))[None, :, None]).clip(0, 255).astype('uint8')); s = suv(); x = 480-(1-sale(t/.7))*1000; d = ImageDraw.Draw(im); d.ellipse((x-360, 486, x+360, 540), fill=(150, 160, 176)); im.paste(s, (int(x-380), 146), s)
    if q == 'barras':
        for i, (r, v) in enumerate(e['barras']):
            u = sale((t-.15-i*.4)/.6); h = 440*v/max(b for _, b in e['barras'])*u; x = 150+i*370; d.rectangle((x, 560-h, x+290, 560), fill=(255, 206, 40) if i else (96, 140, 206)); d.text((x+145, 598), r, font=fuente(64), fill=BLANCO, anchor='mm'); u > .1 and d.text((x+145, 560-h+54), miles(v*u), font=fuente(96), fill=AZ1 if i else BLANCO, anchor='mm')
    if q == 'bateria':
        d.rounded_rectangle((120, 150, 800, 490), 44, outline=BLANCO, width=16); d.rounded_rectangle((808, 250, 856, 390), 16, fill=BLANCO); u = sale((t-.1)/1.2)
        for j in range(8):
            if j/8 < u: x = 152+j*78; g = .75+.25*math.sin(t*7-j*.7); d.rounded_rectangle((x, 182, x+62, 458), 12, fill=(int(40*g), int(226*g), int(130*g)))
        d.polygon([(500, 190), (390, 340), (468, 340), (430, 460), (560, 300), (476, 300)], fill=(255, 214, 40), outline=AZ1)
    if q == 'logo': im = degrade((236, 14, 44), (150, 0, 24)).resize((960, 640)); L = logo(raiz, 470); pegar(im, L, 480, 320, 1+.04*math.sin(t*4))
    return im

def noticiero(e, k, n, prim, P, raiz):
    t = k/FPS; p = k/P; im = degrade(AZ1, AZ2).copy(); d = ImageDraw.Draw(im); T = t+e.get('_t0', 0)
    for j in range(7): x = ((j*260+T*170) % 1820)-370; d.polygon([(x, H), (x+90+j*12, H), (x+690+j*12, 0), (x+600, 0)], fill=(10+j, 30+j*3, 80+j*7))
    seg = e.get('corte') == 'seguido'; s = 0 if prim or seg else 1-sale(k/7)      # todo entra desde el costado, salvo que siga la misma nota
    if e.get('apertura'):
        n_mundo(im, W/2, 690, 400+20*sale(t/.5), T*1.7); d = ImageDraw.Draw(im)
    else:
        pan = n_pantalla(e, t+(2 if seg else 0), raiz); x0 = int(60+s*1080); d.rectangle((x0-10, 370, x0+970, 1030), fill=BLANCO); im.paste(pan, (x0, 380)); d = ImageDraw.Draw(im)
    d.rectangle((60, 250, 380, 336), fill=(226, 10, 38)); d.text((220, 294), 'NOTICIAS', font=fuente(76, 'Bold SemiCondensed'), fill=BLANCO, anchor='mm'); d.rectangle((380, 250, 1020, 336), fill=BLANCO); d.text((410, 294), e.get('marca', 'DEL MUNDO MG'), font=fuente(66, 'Bold SemiCondensed'), fill=AZ1, anchor='lm')
    if e.get('nota'):
        for j in range(e.get('notas', 3)): x = 856+j*54; d.ellipse((x, 274, x+40, 314), fill=(226, 10, 38) if j < e['nota'] else (200, 208, 222)); d.text((x+20, 295), str(j+1), font=fuente(34), fill=BLANCO if j < e['nota'] else AZ1, anchor='mm')
    y = e.get('y', 1066); ls = e['titulo'].split('|'); f0 = lambda t0, l, a: next(fuente(z, 'Bold SemiCondensed') for z in range(t0, 20, -2) if fuente(z, 'Bold SemiCondensed').getlength(l) <= a)
    u = 1 if prim else sale((p-.25)/.6); w = 960*u
    if u > 0:
        h = 118*len(ls)+26; capa = Image.new('RGB', (960, h), BLANCO); cd = ImageDraw.Draw(capa); cd.rectangle((0, 0, 18, h), fill=(226, 10, 38))
        for j, l in enumerate(ls): cd.text((52, 13+118*(j+.5)), l, font=f0(e.get('tam', 112), l, 880), fill=AZ1, anchor='lm')
        im.paste(capa.crop((0, 0, max(1, int(w)), h)), (60, y)); d = ImageDraw.Draw(im)
        if e.get('volanta'): f = f0(54, e['volanta'], 860); vw = f.getlength(e['volanta'])+56; d.rectangle((60, y-70, 60+vw*u, y), fill=(255, 206, 40)); u > .9 and d.text((88, y-34), e['volanta'], font=f, fill=AZ1, anchor='lm')
        if e.get('bajada') and p > e.get('bajada_entra', 1): v = sale((p-e.get('bajada_entra', 1))/.5); d.rectangle((60, y+h, 60+960*v, y+h+96), fill=AZ3); v > .8 and d.text((94, y+h+49), e['bajada'], font=f0(62, e['bajada'], 890), fill=BLANCO, anchor='lm')
    if e.get('boton') and p >= e.get('boton_entra', 1): f = fuente(70, 'Bold SemiCondensed'); bw = f.getlength(e['boton'])/2+60; z = golpe(k-round(e.get('boton_entra', 1)*P)); d.rounded_rectangle((W/2-bw*z, 1428-66*z, W/2+bw*z, 1428+66*z), 66*z, fill=(226, 10, 38)); d.text((W/2, 1428), e['boton'], font=f, fill=BLANCO, anchor='mm')
    if e.get('zocalo'):                                      # cinta de texto que corre
        f = fuente(50, 'SemiBold SemiCondensed'); s0 = e['zocalo']+'   •   '; L = f.getlength(s0); d.rectangle((0, 1560, W, 1640), fill=(226, 10, 38)); x = -(T*260) % L-L
        while x < W: d.text((x, 1601), s0, font=f, fill=BLANCO, anchor='lm'); x += L
    if not prim and k < 9 and e.get('corte') != 'seguido':   # cortinilla en diagonal
        x = -900+k*330
        for j, c in enumerate((AZ3, BLANCO, (226, 10, 38))): d.polygon([(x-j*230, H), (x+240-j*230, H), (x+740-j*230, 0), (x+500-j*230, 0)], fill=c)
    return legal(im, e, 1508)

# ---------- chat ----------
def corridas(s): return [x for x in re.split('([\U0001F300-\U0001FAFF\u2600-\u27BF]+)', s) if x]
def es_emoji(s): return ord(s[0]) > 0x25FF
def ancho_msj(s, t): return sum(letra('seguiemj' if es_emoji(c) else 'seguisb', t).getlength(c) for c in corridas(s))
def escribir(d, x, y, s, t, col):
    for c in corridas(s): f = letra('seguiemj' if es_emoji(c) else 'seguisb', t); d.text((x, y+(2 if es_emoji(c) else 0)), c, font=f, fill=col, anchor='lm', embedded_color=es_emoji(c)); x += f.getlength(c)

@lru_cache(64)
def renglones(s, t, a):
    out = ['']
    for w in s.split(): c = (out[-1]+' '+w).strip(); out[-1:] = [c] if ancho_msj(c, t) <= a or not out[-1] else [out[-1], w]
    return out

def boceto(t, raiz, listo):
    """Foto del chat: un lápiz dibuja un octógono y aparece el logo."""
    im = Image.new('RGB', (620, 560), (250, 246, 234)); d = ImageDraw.Draw(im)
    for y in range(40, 560, 46): d.line((0, y, 620, y), fill=(206, 220, 236), width=3)
    d.line((70, 0, 70, 560), fill=(240, 160, 160), width=3); u = 1 if listo else min(1, t/1.3); fin = (310, 75); v = [(310+205*math.cos(math.radians(22.5+45*i-90)), 280+205*math.sin(math.radians(22.5+45*i-90))) for i in range(9)]; L = u*8
    for i in range(8):
        if L > i: f = min(1, L-i); a, b = v[i], v[i+1]; fin = (a[0]+(b[0]-a[0])*f, a[1]+(b[1]-a[1])*f); d.line((a, fin), fill=(70, 74, 90), width=11)
    if u < 1: x, y = fin; d.polygon([(x, y), (x+34, y-14), (x+176, y-190), (x+146, y-214), (x+12, y-34)], fill=(255, 190, 40)); d.polygon([(x, y), (x+34, y-14), (x+12, y-34)], fill=(60, 50, 50))
    else:
        r = 1 if listo else sale((t-1.3)/.25)
        if r > 0: m = Image.new('RGB', im.size, (222, 8, 36)); pegar(m, logo(raiz, 430), 310, 280); im = Image.blend(im, m, r)
    return im

def burbuja(m, raiz, t=9, listo=True):
    t0 = m.get('tam', 70); yo = m['de'] == 'yo'; col = (222, 8, 36) if yo else BLANCO; tinta = BLANCO if yo else (28, 30, 38)
    if m.get('foto'): w, h = 660, 600
    else: ls = renglones(m['texto'], t0, 790); w = int(max(ancho_msj(l, t0) for l in ls))+84; h = int(len(ls)*t0*1.28)+52
    b = Image.new('RGBA', (w+20, h+26)); d = ImageDraw.Draw(b); d.rounded_rectangle((10, 12, w+9, h+16), 44, fill=(0, 0, 0, 34)); d.rounded_rectangle((10, 6, w+9, h+6), 44, fill=col+(255,)); x = w-34 if yo else 10; d.rectangle((x, h-38, x+44, h+6), fill=col+(255,))
    if m.get('foto'): f = boceto(t, raiz, listo); k = Image.new('L', f.size); ImageDraw.Draw(k).rounded_rectangle((0, 0, 619, 559), 30, fill=255); b.paste(f, (30, 26), k)
    else:
        for j, l in enumerate(ls): escribir(d, 52, 34+t0*1.28*(j+.5), l, t0, tinta)
    return b

@lru_cache
def ch_fondo():
    im = Image.new('RGB', (W, H), (238, 233, 226)); d = ImageDraw.Draw(im); r = np.random.default_rng(2); c = (225, 218, 208)
    for i in range(12):
        for j in range(7): x, y = j*170+(i % 2)*85+r.integers(-14, 14), i*170+r.integers(-14, 14); q = (i*3+j) % 4; q == 0 and d.ellipse((x-26, y-26, x+26, y+26), outline=c, width=7); q == 1 and d.rounded_rectangle((x-32, y-18, x+32, y+18), 12, outline=c, width=7); q == 2 and d.polygon([(x+30*math.cos(math.pi/8+a*math.pi/4), y+30*math.sin(math.pi/8+a*math.pi/4)) for a in range(8)], outline=c, width=7); q == 3 and d.line((x-26, y+18, x, y-22, x+26, y+18), fill=c, width=7)
    return im

def chat(e, k, n, prim, P, raiz):
    """Conversación: cada escena es un mensaje; los anteriores quedan y suben."""
    t = k/FPS; p = k/P; im = ch_fondo().copy(); m = e.get('mensaje'); esc = 0 if prim or not m or m['de'] == 'yo' else e.get('escribe', .7); q = k-round(esc*P); gap = 22
    nuevo = burbuja(m, raiz, max(0, q/FPS), False) if m else None; u = (sale(q/6) if q >= 0 else 0) if m else 0; u = 1 if prim else u
    llevo = sum(burbuja(v, raiz).height+gap for v in e.get('_previos', [])); base = int(min(1470, 470+llevo+((nuevo.height+gap)*u if m else 0)+(130 if m and q < 0 else 0))); y = base      # arranca arriba y baja hasta llenar la pantalla
    if m: y -= int((nuevo.height+gap)*u)
    if m and q < 0: y -= int(130*sale(k/5))
    for v in reversed(e.get('_previos', [])):                # del más nuevo al más viejo
        b = burbuja(v, raiz); y -= b.height+gap
        if y < 60: break
        im.paste(b, (1030-b.width if v['de'] == 'yo' else 50, y), b)
    if m and q < 0:                                          # está escribiendo
        d = ImageDraw.Draw(im); yy = base-120; d.rounded_rectangle((60, yy, 270, yy+104), 48, fill=BLANCO); [d.ellipse((102+j*48, yy+38-12*max(0, math.sin(t*11-j*.9)), 130+j*48, yy+66-12*max(0, math.sin(t*11-j*.9))), fill=(150, 154, 166)) for j in range(3)]
    elif m: z = 1 if prim else min(1.06, .35+.71*sale(q/6))-.06*sale((q-6)/4); b = nuevo; w = int(b.width*z); s = b.resize((w, int(b.height*z)), Image.BILINEAR) if abs(z-1) > .003 else b; im.paste(s, (1030-s.width if m['de'] == 'yo' else 50, base-s.height), s)
    d = ImageDraw.Draw(im); d.rectangle((0, 0, W, 330), fill=(28, 32, 42)); d.ellipse((60, 206, 160, 306), fill=(255, 186, 60)); escribir(d, 82, 256, e.get('avatar', '😎'), 58, BLANCO); d.text((190, 234), e.get('nombre', 'Amigo fierrero'), font=letra('seguisb', 52), fill=BLANCO, anchor='lm'); d.text((190, 286), 'escribiendo…' if m and q < 0 else 'en línea', font=letra('segoeui', 36), fill=(140, 220, 160), anchor='lm')
    if e.get('cierre'):
        v = sale(k/8); im = Image.blend(im, im.filter(ImageFilter.GaussianBlur(14)), v); im = Image.blend(im, Image.new('RGB', (W, H), (222, 8, 36)), .90*v); ls = e['cierre'].split('|'); ts = e.get('tam', [120]*len(ls)); y = e.get('y', 760)-sum(ts)*1.2/2
        for j, (l, tm) in enumerate(zip(ls, ts)):
            y += tm*1.2; en = k-round((.3+j*.5)*P)
            while ancho_msj(l, tm) > 920: tm -= 4
            if en >= 0: w = int(ancho_msj(l, tm)); c = Image.new('RGBA', (w+20, int(tm*1.6))); escribir(ImageDraw.Draw(c), 10, tm*.8, l, tm, BLANCO); pegar(im, c, W/2, y-tm*.6, golpe(en), min(1, (en+1)/3))
        if e.get('boton') and p >= e.get('boton_entra', 2): f = letra('seguisb', 62); w = f.getlength(e['boton'])+120; b = Image.new('RGBA', (int(w), 140)); bd = ImageDraw.Draw(b); bd.rounded_rectangle((0, 0, w-1, 139), 70, fill=BLANCO+(255,)); bd.text((w/2, 68), e['boton'], font=f, fill=(222, 8, 36), anchor='mm'); pegar(im, b, W/2, e.get('boton_y', 1180), golpe(k-round(e.get('boton_entra', 2)*P)))
    return legal(im, e, e.get('legal_y', 1545))

ESTILOS = {'arcade': arcade, 'comic': comic, 'noticiero': noticiero, 'chat': chat}
# 'hud' no se controla: son valores de paso del velocímetro; el dato final va siempre en 'texto'
TEXTOS = ('texto', 'menu', 'tabla', 'rotulos', 'onoma', 'volanta', 'titulo', 'bajada', 'zocalo', 'marca', 'cierre', 'mensaje')

def plano(e):
    """Todo lo que se lee en la escena, para el control de calidad."""
    out = []
    for c in TEXTOS:
        v = e.get(c)
        if c == 'mensaje' and v: v = v.get('texto', '')
        if c == 'rotulos' and v: v = [r[0] for r in v]
        if c == 'onoma' and v: v = v[0]
        if isinstance(v, list): v = ' '.join(' '.join(map(str, x)) if isinstance(x, list) else str(x) for x in v)
        if v: out.append(v.replace('|', ' '))
    return ' '.join(out)

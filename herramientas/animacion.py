"""Esquema animado de un auto híbrido: motor naftero, motor eléctrico, batería y flujo de energía.
El auto es un dibujo genérico, no reproduce un modelo. Modos: ver FLUJOS."""
import math
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFilter, ImageFont
W, H = 1080, 1920
SUELO, OY = 1392, 1010                      # línea del piso y techo del dibujo
CEL, VER, NAR, GRIS = (88, 190, 255), (90, 224, 140), (255, 150, 70), (112, 122, 134)
RUEDAS = ((292, 1322), (806, 1322)); RR = 70
NAFTA, ELEC, BAT = (842, 1190), (690, 1236), (392, 1236)      # centros de cada componente
EJE = (806, 1322)
#           camino de la energía (origen -> destino) y color; el auto mira a la derecha
FLUJOS = {
 'quieto': [], 'enchufe': [], 'intento': [], 'partes': [], 'bateria': [],
 'electrico': [((BAT, ELEC, EJE), CEL)],
 'ambos': [((BAT, ELEC, EJE), CEL), ((NAFTA, EJE), NAR)],
 'carga': [((ELEC, EJE), CEL), ((NAFTA, (842, 1262), (690, 1262), BAT), NAR)],
 'freno': [((EJE, ELEC, BAT), VER)],
}
VEL = {'quieto': 0, 'enchufe': 0, 'intento': 0, 'partes': 0, 'bateria': 0, 'electrico': 260, 'ambos': 620, 'carga': 480, 'freno': 420}
def fuente(t): return ImageFont.truetype('C:/Windows/Fonts/seguisb.ttf', t)
def suave(x): x = max(0, min(1, x)); return x*x*(3-2*x)

@lru_cache
def fondo():
    im = Image.new('RGB', (1, H)); im.putdata([tuple(int(a+(b-a)*min(1, y/SUELO)) for a, b in zip((17, 22, 30), (38, 50, 64))) if y < SUELO else (20, 25, 32) for y in range(H)])
    return im.resize((W, H)).convert('RGBA')

@lru_cache
def carroceria():
    s = 3; im = Image.new('RGBA', (W*s, 460*s)); d = ImageDraw.Draw(im)
    def curva(p0, p1, p2, p3, n=24):
        return [tuple(s*((1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*e) for a, b, c, e in zip(p0, p1, p2, p3)) for t in (i/n for i in range(n+1))]
    P = lambda x, y: (x, y-OY)
    c = (curva(P(150, 1300), P(136, 1240), P(146, 1190), P(168, 1160)) + curva(P(168, 1160), P(214, 1080), P(250, 1044), P(330, 1036))
       + curva(P(330, 1036), P(470, 1022), P(560, 1034), P(612, 1062)) + curva(P(612, 1062), P(660, 1090), P(692, 1124), P(716, 1140))
       + curva(P(716, 1140), P(800, 1146), P(888, 1160), P(926, 1198)) + curva(P(926, 1198), P(944, 1230), P(944, 1270), P(938, 1312))
       + curva(P(938, 1312), P(930, 1330), P(910, 1330), P(890, 1330)) + [(170*s, (1330-OY)*s)])
    d.polygon(c, fill=(206, 216, 226, 46)); d.line(c+[c[0]], fill=(232, 238, 244, 255), width=5*s, joint='curve')
    v = curva(P(214, 1148), P(250, 1084), P(286, 1070), P(340, 1066))+curva(P(340, 1066), P(470, 1054), P(560, 1062), P(596, 1084))+curva(P(596, 1084), P(630, 1104), P(652, 1124), P(668, 1142))
    d.polygon(v, fill=(140, 190, 225, 60)); d.line(v+[v[0]], fill=(200, 214, 226, 255), width=3*s, joint='curve')
    d.line([(436*s, 52*s), (436*s, 140*s)], fill=(200, 214, 226, 255), width=4*s)
    for x, y in RUEDAS: d.ellipse([(x-RR-12)*s, (y-OY-RR-12)*s, (x+RR+12)*s, (y-OY+RR+12)*s], fill=(0, 0, 0, 0))
    return im.resize((W, 460), Image.LANCZOS)

@lru_cache
def rueda():
    s, r = 4, RR; im = Image.new('RGBA', (r*2*s, r*2*s)); d = ImageDraw.Draw(im); c = r*s
    d.ellipse([0, 0, 2*c, 2*c], fill=(12, 15, 19, 255)); d.ellipse([15*s, 15*s, 2*c-15*s, 2*c-15*s], fill=(150, 160, 172, 255)); d.ellipse([20*s, 20*s, 2*c-20*s, 2*c-20*s], fill=(34, 40, 48, 255))
    for k in range(5):
        a = k*math.tau/5; d.line([(c, c), (c+math.cos(a)*48*s, c+math.sin(a)*48*s)], fill=(196, 204, 214, 255), width=11*s)
    d.ellipse([c-14*s, c-14*s, c+14*s, c+14*s], fill=(222, 228, 234, 255)); return im

@lru_cache
def girada(g): return rueda().rotate(-g, Image.BICUBIC).resize((RR*2, RR*2), Image.LANCZOS)

@lru_cache
def luz(color, r=13):
    n = r*6; im = Image.new('RGBA', (n, n), color+(0,)); ImageDraw.Draw(im).ellipse([n/2-r, n/2-r, n/2+r, n/2+r], fill=color+(230,))
    im = im.filter(ImageFilter.GaussianBlur(r*.7)); ImageDraw.Draw(im).ellipse([n/2-r*.55, n/2-r*.55, n/2+r*.55, n/2+r*.55], fill=(255, 255, 255, 255)); return im

def punto(cam, u):
    seg = [math.dist(a, b) for a, b in zip(cam, cam[1:])]; q = u*sum(seg)
    for a, b, l in zip(cam, cam[1:], seg):
        if q <= l: return a[0]+(b[0]-a[0])*q/l, a[1]+(b[1]-a[1])*q/l
        q -= l
    return cam[-1]

def dibujar(modo, t, dur):
    im = fondo().copy(); d = ImageDraw.Draw(im); v = VEL[modo]
    # al frenar el auto se detiene de a poco; dist = distancia recorrida
    dist = v*(t-t*t/(2*dur)) if modo == 'freno' else v*t; marcha = max(0, 1-t/dur) if modo == 'freno' else 1
    d.line([(0, SUELO), (W, SUELO)], fill=(150, 162, 174), width=4)
    for k in range(-1, 6): x = k*240-(dist % 240); d.line([(x, SUELO+52), (x+120, SUELO+52)], fill=(92, 104, 116), width=8)
    im.alpha_composite(carroceria(), (0, OY)); d = ImageDraw.Draw(im)
    act = {'electrico': 'be', 'ambos': 'ben', 'carga': 'ben', 'freno': 'be', 'partes': 'ben', 'bateria': 'b'}.get(modo, '')
    if modo == 'partes': act = 'n'*(t > .5)+'e'*(t > 1.3)+'b'*(t > 2.1)
    col = lambda k, c: c if k in act else GRIS
    for cam, c in FLUJOS[modo]: d.line(cam, fill=tuple(int(x*.55) for x in c), width=8, joint='curve')
    # motor naftero
    x, y = NAFTA; c = col('n', NAR); d.rounded_rectangle((x-46, y-30, x+46, y+34), 10, fill=(28, 34, 42), outline=c, width=5)
    for k in range(3): d.rectangle((x-32+k*24, y-44, x-16+k*24, y-30), fill=c)
    # motor eléctrico
    x, y = ELEC; c = col('e', CEL); d.ellipse((x-40, y-40, x+40, y+40), fill=(28, 34, 42), outline=c, width=5)
    d.polygon([(x+6, y-26), (x-17, y+5), (x-2, y+5), (x-7, y+27), (x+17, y-7), (x+2, y-7)], fill=c)
    # batería con nivel
    x, y = BAT; c = col('b', VER if modo in ('freno', 'carga', 'partes', 'bateria') else CEL); k = t/dur
    niv = {'electrico': .8-.3*k, 'ambos': .7-.25*k, 'carga': .35+.3*k, 'freno': .3+.55*suave(k*1.2), 'bateria': .25+.75*suave(k*1.5)}.get(modo, .6)
    d.rounded_rectangle((x-92, y-34, x+92, y+34), 12, fill=(28, 34, 42), outline=c, width=5); d.rectangle((x+92, y-13, x+102, y+13), fill=c)
    d.rounded_rectangle((x-82, y-24, x-82+164*niv, y+24), 6, fill=c)
    for (cx, cy), b in zip(RUEDAS, (0, 0)):
        w = girada(round(math.degrees(dist/RR)) % 72); im.alpha_composite(w, (cx-RR, cy-RR))
    for cam, c in FLUJOS[modo]:
        n = 6; a = (dist/v if v else 0)*.55
        if marcha > .06:
            for k in range(n):
                px, py = punto(cam, (k/n+a) % 1); l = luz(c); im.alpha_composite(l, (int(px-l.width/2), int(py-l.height/2)))
    d = ImageDraw.Draw(im)
    if modo == 'partes':
        for ini, (cx, cy), txt, c, tx in ((.5, NAFTA, 'Motor naftero', NAR, 700), (1.3, ELEC, 'Motor eléctrico', CEL, 430), (2.1, BAT, 'Batería', VER, 130)):
            if t > ini:
                yy = {700: 900, 430: 820, 130: 900}[tx]; f = fuente(42); w = d.textlength(txt, font=f)
                d.line([(tx+w/2, yy+60), (cx, cy-46)], fill=c, width=4); d.text((tx, yy), txt, font=f, fill=c)
    if modo in ('enchufe', 'intento'):      # intento: busca dónde conectar; enchufe: no hay dónde y se retira
        k = .8+.2*math.sin(t*5) if modo == 'intento' else 1-suave((t-1.7)/.6); x = -330+k*430; y = 1210
        d.line([(x-400, y+90), (x-150, y+60), (x-60, y)], fill=(210, 218, 226), width=16, joint='curve')
        d.rounded_rectangle((x-70, y-42, x+4, y+42), 14, fill=(232, 238, 244)); d.rectangle((x+4, y-24, x+34, y-12), fill=(232, 238, 244)); d.rectangle((x+4, y+12, x+34, y+24), fill=(232, 238, 244))
        q = 0 if modo == 'intento' else suave((t-.15)/.25)
        if q > .02:
            r = 58*q; cx, cy = 112, 1090; d.ellipse((cx-r, cy-r, cx+r, cy+r), fill=(214, 0, 28)); m = r*.42
            d.line([(cx-m, cy-m), (cx+m, cy+m)], fill='white', width=max(1, int(11*q))); d.line([(cx-m, cy+m), (cx+m, cy-m)], fill='white', width=max(1, int(11*q)))
    return im

"""Más dibujos de línea fina para la línea editorial. Los carga editorial.py. Todos genéricos: no copian el diseño de ningún auto.
Campos propios de la escena: energia (hev, phev, ev), cotas (largo, alto), modo, items, compara. Ver README.md."""
import math
import numpy as np
from PIL import Image, ImageDraw
from editorial import (W, H, X, ANCHO, CLARO, TINTA, ROJO, PAPEL, NOCHE, SERIF, ITAL, SANS, FINA, letra, suave, vaiven, bez, arco_c, lineas, tinta, trazar, av, rueda, halo, sumar, trazos_clasico)
VIVO = (226, 78, 88)
color = lambda e: TINTA if e['_oscuro'] else CLARO
acento = lambda e: ROJO if e['_oscuro'] else VIVO

def rojo(im, tr, alto, e): tinta(im, lineas(tr, W, alto), acento(e), (0, e.get('dibujo_y', 420)))

def rotulo(im, s, x, y, t, c, a=1, f=SANS, ancla='ms', giro=0):
    if a <= 0: return
    ft = letra(f, t); w = int(ft.getlength(s))+20; m = Image.new('L', (w, int(t*1.6))); ImageDraw.Draw(m).text((w/2, t*1.15), s, font=ft, fill=int(255*min(1, a)), anchor='ms')
    if giro: m = m.rotate(giro, expand=True, resample=Image.BICUBIC); im.paste(c, (int(x-m.width/2), int(y-m.height/2), int(x-m.width/2)+m.width, int(y-m.height/2)+m.height), m); return
    x0 = int({'m': x-w/2, 'l': x-10, 'r': x-w+10}[ancla[0]]); y0 = int(y-t*1.15); im.paste(c, (x0, y0, x0+w, y0+m.height), m)

def caja(x0, y0, x1, y1, r=0):
    if not r: return [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]
    return arco_c(x0+r, y0+r, r, 180, 270, 8)+arco_c(x1-r, y0+r, r, 270, 360, 8)+arco_c(x1-r, y1-r, r, 0, 90, 8)+arco_c(x0+r, y1-r, r, 90, 180, 8)+[(x0, y0+r)]

def mover(tr, k, dx, dy): return [([(x*k+dx, y*k+dy) for x, y in p], u, an, al) for p, u, an, al in tr]

def suv(im, t, e, raiz):
    """SUV genérico de perfil. 'energia' muestra batería, tanque y enchufe; 'cotas' agrega medidas."""
    a = av(t, e); piso, r, x1, x2 = 420, 67, 279, 797; cy = piso-r
    arriba = bez((104, 352), (92, 320), (94, 280), (112, 246))+bez((112, 246), (130, 212), (220, 200), (322, 188))+bez((322, 188), (370, 150), (410, 112), (452, 98))+bez((452, 98), (540, 72), (700, 70), (800, 88))+bez((800, 88), (880, 102), (920, 150), (950, 196))+bez((950, 196), (976, 214), (984, 270), (976, 330))+[(968, 356)]
    abajo = [(104, 352), (118, 372), (196, 376)]+arco_c(x1, cy, 84, 165, 375, 26)+[(712, 378)]+arco_c(x2, cy, 84, 165, 375, 26)+[(940, 374), (968, 356)]
    q = .45 if e.get('energia') else 1
    tr = [([(30, piso), (1050, piso)], a(0, .9), 1.5, .45), (arriba, a(.1, 1.3), 3, .95), (abajo, a(.2, 1.3), 3, .95), ([(376, 186), (468, 116), (606, 99), (606, 184), (376, 186)], a(.7, .8), 2, .75), ([(626, 184), (626, 98), (764, 102), (838, 132), (850, 180), (626, 184)], a(.8, .8), 2, .75),
          ([(616, 184), (616, 352)], a(1, .5), 1.4, .5*q), ([(404, 190), (400, 300), (372, 350)], a(1, .5), 1.4, .5*q), (bez((108, 268), (380, 236), (700, 234), (974, 240)), a(.9, .9), 1.4, .5*q), ([(112, 248), (178, 228), (168, 250), (110, 266)], a(1, .5), 2, .8), ([(950, 200), (912, 214), (926, 238), (972, 238)], a(1, .5), 2, .8),
          ([(546, 214), (584, 213)], a(1.2, .3), 2.4, .7*q), ([(766, 212), (804, 212)], a(1.2, .3), 2.4, .7*q), ([(388, 170), (366, 172), (362, 190), (392, 190)], a(1.1, .4), 2, .7)]
    trazar(im, tr+rueda(x1, cy, r, a, .5, 10)+rueda(x2, cy, r, a, .6, 10), 600, t, e); y = e.get('dibujo_y', 420); c = color(e)
    k = e.get('energia')
    if k:
        b = av(t, {**e, 'adelanto': e.get('adelanto2', 0)}); w = {'hev': 84, 'phev': 170, 'ev': 300}[k]; x0 = 392; n = {'hev': 3, 'phev': 6, 'ev': 11}[k]; R = [(caja(x0, 296, x0+w, 346, 8), b(.5, .7), 3.4, 1)]+[([(x0+w*i/n, 302), (x0+w*i/n, 340)], b(.8+i*.04, .3), 1.8, .8) for i in range(1, n)]
        R += [(arco_c(222, 292, 25), b(.7, .6), 3, 1)]+[([(222+9*math.cos(z+t*3), 292+9*math.sin(z+t*3)), (222+25*math.cos(z+t*3), 292+25*math.sin(z+t*3))], b(1, .3), 1.8, .8) for z in (0, 2.09, 4.19)]
        R.append(([(247, 306), (330, 322), (x0, 322)], b(1, .5), 2.2, .9))
        if k != 'hev': R += [(bez((972, 288), (1040, 288), (1010, 470), (900, 500))+[(700, 500)], b(.9, .9), 3, 1), (caja(630, 480, 700, 520, 10), b(1.3, .5), 3, 1), ([(630, 490), (606, 490)], b(1.5, .3), 3, 1), ([(630, 510), (606, 510)], b(1.5, .3), 3, 1), (arco_c(966, 288, 12), b(.8, .3), 3, 1)]
        rojo(im, R, 600, e)
        if k != 'ev': tinta(im, lineas([(caja(888, 282, 946, 340, 12), b(.6, .7), 3, 1), ([(888, 312+3*math.sin(t*3)), (946, 312-3*math.sin(t*3))], b(.9, .4), 2, .8), ([(946, 292), (972, 270)], b(.9, .3), 2, .8)], W, 600), c, (0, y))
    for m in e.get('cotas', []):
        u = suave((t-.5)/1.0); s = m[1]
        if m[0] == 'largo': xm = (94+984)/2; g = 445*u; rojo(im, [([(xm-g, 478), (xm+g, 478)], 1, 2.6, 1), ([(94, 458), (94, 498)], u, 2.6, 1), ([(984, 458), (984, 498)], u, 2.6, 1)], 600, e); rotulo(im, s, xm, y+548, 46, acento(e), (t-.8)/.5)
        if m[0] == 'alto': rojo(im, [([(1034, 420), (1034, 420-346*u)], 1, 2.6, 1), ([(1014, 420), (1054, 420)], u, 2.6, 1), ([(1014, 74), (1054, 74)], u, 2.6, 1)], 600, e); rotulo(im, s, 1000, y+20, 46, acento(e), (t-.8)/.5, ancla='rs')

def frente(im, t, e, raiz):
    """SUV genérico de frente, entrando en una cochera. 'cota' marca el ancho; 'dudas' marca el lugar libre a los costados."""
    a = av(t, e); x0, x1, piso = 150, 930, 560; tr = [([(60, piso), (1020, piso)], a(0, .9), 1.8, .6), ([(x0, piso), (x0, 40), (x1, 40), (x1, piso)], a(.1, 1.2), 3.2, .95), ([(x0-34, piso), (x0-34, 6), (x1+34, 6), (x1+34, piso)], a(.3, 1.2), 1.8, .6)]
    tr += [([(x0, 40+i*14), (x1, 40+i*14)], a(.6+i*.08, .6), 1.2, .45) for i in range(1, 5)]; s = 1; lado = lambda p: [(1080-x, y) for x, y in p]
    med = [(540, 128)]+bez((540, 128), (440, 128), (420, 132), (404, 150))+bez((404, 150), (380, 200), (362, 250), (346, 286))+bez((346, 286), (306, 300), (296, 340), (296, 400))+[(296, 470), (312, 510), (540, 510)]
    par = bez((372, 280), (392, 220), (408, 180), (420, 160))+[(540, 154)]; luz = bez((306, 356), (340, 340), (380, 346), (410, 372))+[(400, 390), (320, 386), (306, 356)]; esp = caja(276, 246, 336, 286, 12); rue = [(310, 510), (310, 556), (374, 556), (374, 510)]
    for p, d, an, al in ((med, .4, 3, .95), (par, .8, 2, .75), (luz, 1, 2.2, .85), (esp, 1, 2.2, .85), (rue, .9, 2.6, .9), ([(540, 300), (380, 296), (346, 286)], 1, 1.4, .5), ([(540, 402), (430, 402), (414, 460), (540, 460)], 1.1, 1.8, .7), ([(420, 421), (540, 421)], 1.2, 1.1, .4), ([(417, 440), (540, 440)], 1.2, 1.1, .4), ([(540, 280), (372, 280)], .9, 1.8, .7)):
        tr += [(p, a(d, .8), an, al), (lado(p), a(d, .8), an, al)]
    trazar(im, tr, 640, t, e); y = e.get('dibujo_y', 420); u = suave((t-.5)/1)
    if e.get('cota'): g = 244*u; rojo(im, [([(540-g, 606), (540+g, 606)], 1, 2.6, 1), ([(296, 588), (296, 624)], u, 2.6, 1), ([(784, 588), (784, 624)], u, 2.6, 1)], 640, e); rotulo(im, e['cota'], 540, y+676, 46, acento(e), (t-.8)/.5)
    if e.get('dudas'):
        g = 1+.06*math.sin(t*3)
        for i, (p, q) in enumerate(((158, 270), (810, 922))): c = (p+q)/2; L = (q-p)/2*u*g*.92; rojo(im, [([(c-L, 330), (c+L, 330)], 1, 2.6, 1), ([(c-L+14, 318), (c-L, 330), (c-L+14, 342)], u, 2.6, 1), ([(c+L-14, 318), (c+L, 330), (c+L-14, 342)], u, 2.6, 1)], 640, e); rotulo(im, '?', c, y+300, 60, acento(e), (t-.7)/.5, SERIF)

def auto_arriba(cx, cy, a, d=0, w=124, h=262):
    x0, x1, y0, y1 = cx-w/2, cx+w/2, cy-h/2, cy+h/2; f = lambda p: [(cx+x*w/2, cy+y*h/2) for x, y in p]
    cuerpo = bez((x0, cy), (x0, y0+20), (x0+6, y0), (cx, y0))+bez((cx, y0), (x1-6, y0), (x1, y0+20), (x1, cy))+bez((x1, cy), (x1, y1-14), (x1-6, y1), (cx, y1))+bez((cx, y1), (x0+6, y1), (x0, y1-14), (x0, cy))
    return [(cuerpo, a(d, .9), 3, .95), (f([(-.78, -.30), (-.62, -.46), (0, -.50), (.62, -.46), (.78, -.30), (.62, -.12), (-.62, -.12), (-.78, -.30)]), a(d+.3, .7), 1.8, .75), (f([(-.62, .50), (.62, .50), (.76, .74), (-.76, .74), (-.62, .50)]), a(d+.4, .6), 1.8, .7), (f([(-.62, -.12), (-.62, .50)]), a(d+.4, .5), 1.4, .55), (f([(.62, -.12), (.62, .50)]), a(d+.4, .5), 1.4, .55),
            (f([(-1, -.28), (-1.24, -.24), (-1.2, -.14), (-1, -.18)]), a(d+.5, .4), 2, .8), (f([(1, -.28), (1.24, -.24), (1.2, -.14), (1, -.18)]), a(d+.5, .4), 2, .8)]

def cenital(im, t, e, raiz):
    """Vista de arriba. modo 'punto': un auto entra en el punto ciego ('aviso' enciende el espejo). 'freno': se acerca al de adelante y frena. 'camara': imagen alrededor del auto."""
    a = av(t, e); y = e.get('dibujo_y', 250); alto = 680; modo = e.get('modo', 'punto'); t2 = t+e.get('desde', 0); tr = []
    if modo == 'camara':
        tr = auto_arriba(540, 330, a, 0, 170, 350); trazar(im, tr, alto, t, e); u = suave((t-.4)/1.2); n = e.get('grados', 360); R = []
        for i in range(3): q = (t*.35+i/3) % 1; g = 210+130*q; al = u*math.sin(math.pi*q)*.95; R.append((arco_c(540, 330, g*.78, 90-n/2, 90+n/2, 60, g*1.0), 1, 2.6, max(.02, al)))
        rojo(im, R, alto, e); return
    freno = modo == 'freno'; xs = (360, 720) if freno else (300, 780); v = 1.0
    if freno: T = e.get('frena_en', 99); v = 1-vaiven((t2-T)/1.4); av_ = t2 if t2 < T else T+1.4*sum(1-vaiven(i/40) for i in range(int(40*min(1, (t2-T)/1.4))))/40;
    else: av_ = t2
    tr += [([(x, 0), (x, alto)], a(0, .9), 1.8, .6) for x in xs]
    if not freno: tr += [([(540, max(0, y0)), (540, min(alto, y0+66))], a(.2, .5), 2.2, .6) for i in range(-1, 6) if (y0 := i*136+(av_*230) % 136) < alto and y0+66 > 0]
    else: tr += [([(x, max(0, y0)), (x, min(alto, y0+40))], a(.2, .5), 1.6, .35) for x in (318, 762) for i in range(-1, 9) if (y0 := i*90+(av_*230) % 90) < alto and y0+40 > 0]
    if freno:
        yo = 520-70*vaiven(t2/max(.1, min(T, 5))); tr += auto_arriba(540, 142, a, .1)+auto_arriba(540, yo, a, .2); trazar(im, tr, alto, t, e); R = []; punta = yo-131
        if e.get('ondas', 1):
            for i in range(3): q = (t2*.8+i/3) % 1; g = 20+max(10, punta-283)*q; R.append((arco_c(540, punta+10, max(6, g), -122, -58, 16), 1, 2.8, max(.02, math.sin(math.pi*q))))
        rojo(im, R, alto, e) if R else None; f = vaiven((t2-T)/.25)
        if f > 0: rojo(im, [([(540-54, yo+128), (540-22, yo+131)], 1, 7, f), ([(540+22, yo+131), (540+54, yo+128)], 1, 7, f)], alto, e); [sumar(im, halo(90, (200, 40, 50), .3), 540+s*40, y+yo+130, f*.9) for s in (-1, 1)] if not e['_oscuro'] else None
        for s in (-1, 1): e['_oscuro'] or sumar(im, halo(70, (190, 36, 46), .3), 540+s*40, y+272, .75)
        return
    otro = 760-330*vaiven(t2/e.get('llega', 3.2)); yo = 230; tr += auto_arriba(420, yo, a, .1)+auto_arriba(660, otro, a, .1); trazar(im, tr, alto, t, e)
    zona = [(492, yo-22), (772, yo+92), (772, yo+330), (492, yo+150), (492, yo-22)]; m = Image.new('L', (W, alto)); d = ImageDraw.Draw(m); d.polygon(zona, fill=int(70*a(.5, .8))); im.paste(acento(e), (0, y, W, y+alto), m)
    rojo(im, [(zona, a(.4, 1), 2, .8)], alto, e)
    if e.get('aviso'): b = .55+.45*math.cos(t*7); rojo(im, [(caja(500, yo-44, 528, yo-22, 6), 1, 5, b)], alto, e); e['_oscuro'] or sumar(im, halo(120, (226, 90, 70), .5), 514, y+yo-33, b)

def curva(im, t, e, raiz):
    """Velocidad a lo largo del viaje: 'ciudad' (arranca y frena) o 'ruta' (casi constante). 'recarga' marca las frenadas."""
    a = av(t, e); alto = 560; x0, x1, base = X, 984, 470; xs = np.linspace(0, 1, 260); ciudad = e.get('modo', 'ciudad') == 'ciudad'
    v = np.clip(np.abs(np.sin(xs*math.pi*4))**.7*(.62+.38*np.sin(xs*9+1)**2), 0, 1) if ciudad else np.clip(xs*7, 0, 1)*(.86+.035*np.sin(xs*21))*np.clip((1-xs)*9, 0, 1)**.5
    p = [(x0+(x1-x0)*x, base-360*q) for x, q in zip(xs, v)]; u = vaiven((t+e.get('adelanto', 0))/e.get('dura', 2.6)); n = max(2, int(len(p)*u)); tr = [([(x0, base), (x1, base)], a(-.3, .8), 1.8, .6), ([(x0, base), (x0, 60)], a(-.3, .8), 1.8, .6), (p[:n], 1, 3.6, .95)]
    tr += [([(x0, base-120*i), (x1, base-120*i)], a(0, 1), 1, .18) for i in (1, 2, 3)]; trazar(im, tr, alto, t, e); y = e.get('dibujo_y', 420); rotulo(im, 'Velocidad', x0+14, y+88, 32, color(e), a(.1, .5)*.8, ancla='ls'); rotulo(im, 'Tiempo', x1, y+base+46, 32, color(e), a(.1, .5)*.8, ancla='rs')
    if e.get('recarga'):
        R = []; i = 0
        while i < n-1:
            j = i
            while j < n-1 and v[j+1] < v[j]-1e-4: j += 1
            if j > i+3: R.append((p[i:j+1], 1, 6, 1)); m = Image.new('L', (W, alto)); ImageDraw.Draw(m).polygon(p[i:j+1]+[(p[j][0], base), (p[i][0], base)], fill=46); im.paste(acento(e), (0, y, W, y+alto), m)
            i = max(j, i+1)
        R and rojo(im, R, alto, e)
    cx, cy = p[n-1]; ImageDraw.Draw(im).ellipse((cx-9, y+cy-9, cx+9, y+cy+9), fill=acento(e))

def volante(im, t, e, raiz):
    """Volante genérico que gira apenas."""
    a = av(t, e); g = math.radians(e.get('giro', 16))*math.sin(t*1.1); c, s = math.cos(g), math.sin(g); cx, cy = 540, 320; R = 285
    tr = [(arco_c(0, 0, R, -90, 270, 90), a(0, 1.1), 3.2, .95), (arco_c(0, 0, R-38, -90, 270, 90), a(.1, 1.1), 2.2, .8), (bez((-96, -40), (-90, -84), (90, -84), (96, -40))+bez((96, -40), (92, 60), (50, 92), (0, 94))+bez((0, 94), (-50, 92), (-92, 60), (-96, -40)), a(.5, .8), 2.6, .9)]
    for k in (-1, 1): tr += [([(k*96, -34), (k*(R-40), -46)], a(.7, .5), 2.4, .85), ([(k*88, 34), (k*(R-46), 40)], a(.7, .5), 2.4, .85), *([] if e.get('simple') else [(caja(min(k*118, k*196), -22, max(k*118, k*196), 18, 12), a(1, .5), 1.5, .55)]), ([(k*26, 90), (k*34, R-40)], a(.8, .5), 2.4, .85)]
    tr = [([(cx+x*c-v*s, cy+x*s+v*c) for x, v in p], u, an, al) for p, u, an, al in tr]; trazar(im, tr, 640, t, e)

def compara(im, t, e, raiz):
    """Dos tamaños a escala. compara: [nombre, medida, texto] x2. forma: pantalla o llanta."""
    a = av(t, e); y = e.get('dibujo_y', 420); (n1, m1, s1), (n2, m2, s2) = e['compara']; tr = []
    for i, (n, m, s) in enumerate(((n1, m1, s1), (n2, m2, s2))):
        if e.get('forma') == 'llanta':
            cx = (300, 780)[i]; r = m*11.4; tr += rueda(cx, 420-r, r, a, i*.4, 10)
        else:
            w = m*34; h = w*.42; x0 = X if i == 0 else 984-w; cx = x0+w/2; tr += [(caja(x0, 420-h, x0+w, 420, 16), a(i*.4, 1), 3.2, .95), (caja(x0+14, 434-h, x0+w-14, 406, 8), a(.3+i*.4, .9), 1.5, .5), ([(x0+w*.34, 440-h), (x0+w*.34, 400)], a(.7+i*.4, .5), 1.3, .45), (bez((x0+w*.42, 390), (x0+w*.6, 400-h*.7), (x0+w*.7, 400), (x0+w*.92, 450-h)), a(.8+i*.4, .8), 2, .7)]
        rotulo(im, n, cx, y+500, 40, color(e), a(.4+i*.4, .5)); rotulo(im, s, cx, y+566, 60, acento(e) if i else color(e), a(.6+i*.4, .5), SERIF)
    tr.append(([(X, 420), (984, 420)], a(0, .8), 1.4, .4)); trazar(im, tr, 460, t, e)

def lista(im, t, e, raiz):
    """Renglones con regla fina. items: texto o [izquierda, derecha]."""
    y = e.get('dibujo_y', 380); d = ImageDraw.Draw(im); c = color(e); fino = tuple(int(q*.28+w*.72) for q, w in zip(c, PAPEL if e['_oscuro'] else NOCHE)); al = e.get('renglon', 124); tam = e.get('letra', 62)
    for i, it in enumerate(e['items']):
        q = t+(9 if e.get('ya_estan') else 0)-.1-i*e.get('ritmo', .38); u = suave(q/.8); yy = y+i*al; iz, de = (it, None) if isinstance(it, str) else it
        if u <= 0: continue
        w = int(ANCHO*u); d.rectangle((X, yy+34, X+w, yy+35), fill=fino); rotulo(im, iz, X-2, yy+int(10*(1-u)), tam, c, q/.45, SERIF, 'ls'); de and rotulo(im, de, X+ANCHO, yy, 36, acento(e), (q-.2)/.45, SANS, 'rs')

def medalla(im, t, e, raiz):
    a = av(t, e); cx, cy = 540, 440; k = 1+.0*t; r = 150; tr = [([(430, 20), (505, 296)], a(0, .8), 2.8, .9), ([(520, 20), (560, 284)], a(.05, .8), 2.8, .9), ([(650, 20), (575, 296)], a(.1, .8), 2.8, .9), ([(560, 20), (540, 150)], a(.1, .6), 2.8, .9), ([(430, 20), (520, 20)], a(.1, .4), 2.4, .8), ([(560, 20), (650, 20)], a(.1, .4), 2.4, .8), (arco_c(cx, cy, r), a(.4, 1), 3.2, .95), (arco_c(cx, cy, r-18), a(.5, 1), 1.6, .6)]
    for s in (-1, 1):
        tr.append(([(cx+s*98*math.cos(z), cy+98*math.sin(z)) for z in np.linspace(math.pi*.45, -math.pi*.32, 24)], a(.8, .8), 1.8, .8))
        for z in np.linspace(math.pi*.36, -math.pi*.28, 8): x, v = cx+s*98*math.cos(z), cy+98*math.sin(z); tr += [(bez((x, v), (x+s*18, v-6), (x+s*24, v-22), (x+s*12, v-34), 10), a(1+z*.0, .5), 1.6, .75), (bez((x, v), (x-s*14, v-8), (x-s*20, v-20), (x-s*16, v-32), 10), a(1.1, .5), 1.6, .75)]
    trazar(im, tr, 640, t, e); rotulo(im, '1', cx, e.get('dibujo_y', 420)+cy+44, 130, acento(e), a(1.1, .5), SERIF)

def remolque(im, t, e, raiz):
    """Biplaza de los años 20 tirando de un acoplado cargado."""
    a = av(t, e); k = .64; b = 3*math.sin(t*9)*(.5+.5*math.sin(t*2.1)); tr = mover([q for q in trazos_clasico(a) if q[0][0][0] != 40], k, -30, 420*(1-k)); piso = 420
    tr += [([(30, piso), (1050, piso)], a(0, .9), 1.6, .5), ([(560, 372), (668, 372)], a(.6, .5), 2.6, .9), (caja(668, 262+b, 980, 380+b), a(.5, 1), 3, .95), ([(668, 302+b), (980, 302+b)], a(.9, .5), 1.4, .5), ([(668, 341+b), (980, 341+b)], a(.9, .5), 1.4, .5)]+rueda(824, 372, 48, a, .6, 10)
    for i, x in enumerate((716, 806, 896)): tr += [(caja(x, 196+b, x+70, 262+b, 8), a(.9+i*.12, .5), 2.2, .85), (arco_c(x+35, 196+b, 35, 180, 360, 12, 12), a(1+i*.12, .4), 1.8, .7)]
    trazar(im, tr, 470, t, e)

def barco(im, t, e, raiz):
    """Carguero de los años 40 con un auto en cubierta, sobre el oleaje."""
    a = av(t, e); b = 6*math.sin(t*1.3); f = lambda p: [(x, v+b) for x, v in p]; casco = bez((90, 300), (110, 360), (140, 410), (190, 440))+[(890, 440)]+bez((890, 440), (930, 400), (960, 340), (994, 270))+[(850, 290), (700, 300), (90, 300)]
    tr = [(f(casco), a(0, 1.4), 3.2, .95), (f([(112, 350), (960, 350)]), a(.5, .8), 1.4, .5), (f([(430, 300), (430, 200), (620, 200), (620, 300)]), a(.5, .8), 2.6, .9), (f([(456, 200), (456, 146), (594, 146), (594, 200)]), a(.7, .7), 2.4, .85), (f([(500, 146), (504, 60), (556, 60), (560, 146)]), a(.8, .6), 2.6, .9), (f([(503, 84), (557, 84)]), a(1, .3), 1.8, .7), (f([(260, 300), (260, 90)]), a(.8, .5), 2.4, .85), (f([(260, 110), (380, 270)]), a(1, .4), 1.6, .7), (f([(760, 298), (760, 90)]), a(.8, .5), 2.4, .85), (f([(760, 110), (660, 260)]), a(1, .4), 1.6, .7)]
    tr += [(f(caja(452+i*36, 222, 474+i*36, 244)), a(1, .4), 1.4, .6) for i in range(5)]; tr += mover([(p, u, 1.9, al) for p, u, an, al in trazos_clasico(a) if p[0][0] != 40], .22, 748, 204+b)
    hu = [(530+18*math.sin(k*.5+t*2)+k*9, 54+b-k*5) for k in range(14)]; tr.append((hu, a(1.1, .8), 2, .5))
    for i, (yy, am) in enumerate(((452, 9), (492, 12), (538, 14), (590, 16))): tr.append(([(x, yy+am*math.sin(x*.016+t*(1.6-.2*i)+i*1.7)) for x in range(0, W+20, 20)], a(.1+i*.12, 1), 2, .75-.13*i))
    trazar(im, tr, 640, t, e)

def colegio(im, t, e, raiz):
    """Frente gótico de un colegio universitario inglés."""
    a = av(t, e); base = 600; oj = lambda cx, w, y0, y1: [(cx-w, y1)]+[(cx-w, y0)]+bez((cx-w, y0), (cx-w, y0-w*.9), (cx-w*.4, y0-w*1.5), (cx, y0-w*1.9))+bez((cx, y0-w*1.9), (cx+w*.4, y0-w*1.5), (cx+w, y0-w*.9), (cx+w, y0))+[(cx+w, y1)]
    tr = [([(50, base), (1030, base)], a(0, .9), 1.8, .6), ([(300, base), (300, 170), (540, 96), (780, 170), (780, base)], a(.1, 1.3), 3, .95), (oj(540, 130, 330, 470), a(.5, 1), 2.8, .9), (oj(540, 62, 548, base), a(.8, .8), 2.6, .9)]
    tr += [([(x, 470), (x, 330-abs(130-abs(x-540))*1.15)], a(.9, .6), 1.5, .55) for x in (462, 514, 566, 618)]+[([(410, 470), (670, 470)], a(.8, .5), 2, .7), ([(410, 396), (670, 396)], a(1, .5), 1.4, .5)]
    for s in (-1, 1):
        x = 540+s*276; tr += [([(x-38, base), (x-38, 120), (x+38, 120), (x+38, base)], a(.3, 1.2), 2.8, .9), ([(x-46, 120), (x+46, 120)], a(.8, .4), 2.4, .8), ([(x-34, 120), (x, 16), (x+34, 120)], a(.7, .7), 2.4, .85), (oj(x, 16, 260, 320), a(1, .5), 1.6, .65), (oj(x, 16, 420, 480), a(1.1, .5), 1.6, .65)]
        tr += [([(540+s*(320+j), base), (540+s*(320+j), 380), (540+s*(320+j+66), 380), (540+s*(320+j+66), base)], a(.7+j*.002, .8), 1.9, .7) for j in (0, 80)]+[(oj(540+s*(353+j), 17, 470, 530), a(1+j*.002, .5), 1.4, .55) for j in (0, 80)]
    trazar(im, tr, 640, t, e)

def coupe(im, t, e, raiz):
    """Cupé clásico de los años 60, genérico, de perfil."""
    a = av(t, e); piso, r, x1, x2 = 340, 70, 262, 800; cy = piso-r
    arriba = bez((90, 246), (90, 188), (140, 172), (230, 160))+bez((230, 160), (330, 146), (420, 144), (474, 148))+bez((474, 148), (510, 104), (540, 72), (572, 66))+bez((572, 66), (680, 48), (770, 76), (880, 136))+bez((880, 136), (930, 160), (975, 170), (990, 190))+[(994, 246)]
    abajo = [(90, 246), (102, 278), (172, 286)]+arco_c(x1, cy, 86, 175, 365, 26)+[(706, 294)]+arco_c(x2, cy, 86, 175, 365, 26)+[(972, 276), (994, 246)]
    tr = [([(30, piso), (1050, piso)], a(0, .9), 1.5, .45), (arriba, a(.1, 1.3), 3, .95), (abajo, a(.2, 1.3), 3, .95), ([(508, 146), (582, 80), (672, 74), (680, 146), (508, 146)], a(.7, .7), 2, .8), ([(698, 146), (690, 75)]+bez((690, 75), (750, 78), (790, 104), (826, 138))+[(698, 146)], a(.8, .7), 2, .8),
          ([(560, 150), (566, 278), (690, 274), (700, 150)], a(1, .7), 1.4, .55), (bez((96, 220), (330, 204), (700, 206), (990, 216)), a(.9, .9), 1.4, .5), (arco_c(120, 210, 19, 0, 360, 30, 24), a(1, .4), 2, .8), ([(664, 190), (688, 190)], a(1.2, .3), 2.2, .7), ([(54, 266), (106, 266)], a(1, .3), 3, .8), ([(966, 260), (1018, 260)], a(1, .3), 3, .8), ([(330, 146), (360, 134), (430, 134), (450, 146)], a(1.1, .5), 1.8, .7)]
    trazar(im, tr+rueda(x1, cy, r, a, .5, 24)+rueda(x2, cy, r, a, .6, 24), 400, t, e)

def biplaza(im, t, e, raiz):
    """Descapotable moderno, genérico. 'puerta' es el segundo en que la puerta empieza a subir."""
    a = av(t, e); piso, r, x1, x2 = 470, 76, 256, 812; cy = piso-r; dy = 130; f = lambda p: [(x, v+dy) for x, v in p]
    arriba = bez((74, 250), (70, 214), (110, 196), (180, 182))+bez((180, 182), (300, 156), (400, 150), (470, 152))+bez((470, 152), (520, 120), (556, 104), (590, 100))+[(596, 108), (540, 154)]
    cola = [(540, 154), (716, 156)]+bez((716, 156), (740, 118), (772, 116), (800, 144))+bez((800, 144), (880, 148), (950, 160), (1000, 176))+bez((1000, 176), (1010, 210), (1006, 250), (992, 280)); cab = arco_c(664, 150, 28, 180, 360, 16, 34)
    abajo = [(74, 250), (92, 290), (164, 300)]+arco_c(x1, cy-dy, 92, 160, 380, 26)+[(712, 304)]+arco_c(x2, cy-dy, 92, 160, 380, 26)+[(960, 300), (992, 280)]
    tr = [([(30, piso), (1050, piso)], a(0, .9), 1.5, .45), (f(arriba), a(.1, 1.1), 3, .95), (f(cola), a(.3, 1.1), 3, .95), (f(abajo), a(.2, 1.3), 3, .95), (f(cab), a(1, .4), 2, .75), (f([(92, 224), (190, 206), (176, 222), (96, 236)]), a(1, .4), 2.2, .85), (f([(930, 172), (1002, 190)]), a(1, .4), 3, .85), (f(bez((110, 262), (300, 238), (360, 236), (468, 240))), a(.9, .7), 1.4, .5), (f(bez((704, 236), (800, 220), (920, 214), (1002, 220))), a(.9, .7), 1.4, .5)]
    u = vaiven((t-e['puerta'])/1.8) if 'puerta' in e else 0; z = -math.radians(62)*u; ox, oy = 474, 200; pu = [(476, 158), (474, 200), (490, 296), (690, 296), (706, 240), (700, 158), (476, 158)]; g = lambda p: f([(ox+(x-ox)*math.cos(z)-(v-oy)*math.sin(z), oy+(x-ox)*math.sin(z)+(v-oy)*math.cos(z)) for x, v in p])
    tr += [(g(pu), a(.9, .8), 2.6, .95), (g([(650, 184), (684, 184)]), a(1.2, .3), 2.2, .7), (g([(500, 226), (696, 218)]), a(1.2, .4), 1.3, .5)]
    if u > .02: tr += [(f([(476, 158), (482, 296), (694, 296), (704, 158)]), u, 1.4, .45), (f(bez((590, 270), (580, 200), (640, 180), (668, 190))), u, 1.6, .55)]
    trazar(im, tr+rueda(x1, cy, r, a, .5, 10)+rueda(x2, cy, r, a, .6, 10), 560, t, e)

def matafuego(im, t, e, raiz):
    """Matafuego y baliza triangular."""
    a = av(t, e); cx = 340; tr = [([(120, 600), (960, 600)], a(0, .8), 1.5, .45), (caja(cx-88, 170, cx+88, 600, 46), a(.1, 1.2), 3.2, .95), ([(cx-26, 170), (cx-26, 128), (cx+26, 128), (cx+26, 170)], a(.6, .5), 2.6, .9), ([(cx-20, 128), (cx-104, 92)], a(.8, .4), 3, .9), ([(cx-20, 112), (cx-90, 50)], a(.8, .4), 3, .9), (bez((cx+26, 146), (cx+150, 130), (cx+150, 330), (cx+118, 440)), a(.8, .8), 3, .9), ([(cx+106, 436), (cx+130, 446), (cx+112, 506), (cx+84, 496), (cx+106, 436)], a(1.2, .4), 2.4, .85), (caja(cx-62, 290, cx+62, 450, 10), a(.8, .7), 1.8, .65), (arco_c(cx, 150, 15), a(1, .4), 1.8, .8)]
    tr += [([(cx-40, 330+i*30), (cx+40-(i % 2)*24, 330+i*30)], a(1.1+i*.05, .3), 1.4, .5) for i in range(4)]; b = (740, 330); T = lambda k: [(b[0], 470-230*k), (b[0]+200*k, 470+110*k), (b[0]-200*k, 470+110*k), (b[0], 470-230*k)]
    tr += [([(660, 600), (720, 580)], a(1, .4), 2.4, .8), ([(820, 600), (760, 580)], a(1, .4), 2.4, .8)]; trazar(im, tr, 640, t, e); rojo(im, [(T(1), a(.4, 1), 4, 1), (T(.62), a(.7, .9), 3, .9)], 640, e)

def faro(im, t, e, raiz):
    """Faro que se enciende y barre la oscuridad."""
    a = av(t, e); y = e.get('dibujo_y', 300); cx, cy = 770, 330; u = vaiven((t-.35)/.7); o = e['_oscuro']
    if not o: sumar(im, halo(700, (255, 226, 178), 0), cx-120, y+cy, .55*u); sumar(im, halo(320, (255, 240, 212), 1), cx, y+cy, .9*u)
    tr = [(arco_c(cx, cy, 170, -90, 270, 80), a(-.3, .9), 3.2, .95), (arco_c(cx, cy, 142, -90, 270, 80), a(-.2, .9), 1.8, .7), (arco_c(cx, cy, 46), a(0, .7), 2.2, .8), (bez((cx+40, cy-166), (cx+190, cy-150), (cx+250, cy-60), (cx+262, cy+40)), a(.1, .7), 2.6, .85), (bez((cx+40, cy+166), (cx+160, cy+160), (cx+230, cy+120), (cx+262, cy+40)), a(.1, .7), 2.6, .85)]
    tr += [([(cx-190, cy+k*(26+30*i)), (cx-190-(560+30*math.sin(t*2+i))*u, cy+k*(60+92*i))], 1 if u > .02 else 0, 2-.3*i, .6-.12*i) for i in range(4) for k in (-1, 1)]; trazar(im, tr, 680, t, e)

NUEVOS = {'suv': suv, 'frente': frente, 'cenital': cenital, 'curva': curva, 'volante': volante, 'compara': compara, 'lista': lista, 'medalla': medalla, 'remolque': remolque, 'barco': barco, 'colegio': colegio, 'coupe': coupe, 'biplaza': biplaza, 'matafuego': matafuego, 'faro': faro}

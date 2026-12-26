"""Arma carruseles de Instagram (1080x1350 por lámina) desde una receta JSON.
  python herramientas/carrusel.py 3-proyectos/carrusel-XX.json
Deja las láminas numeradas y texto.txt en 4-para-aprobar/carrusel-XX/, y una vista de conjunto en plan/control/.
Pinta un solo lienzo largo y lo corta en láminas: lo que cruza un borde sigue en la siguiente. Capas y opciones en README.md."""
import json, re, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter
import editorial, dibujos
from editorial import CLARO, ROJO, TINTA, letra, lineas, marca, papel, recorte, vertices
R = Path(__file__).resolve().parent.parent
W, H = 1080, 1350
VIVO = (222, 44, 52)
GRIS = (176, 182, 190)
COLOR = {'claro': CLARO, 'blanco': (255, 255, 255), 'rojo': VIVO, 'granate': ROJO, 'tinta': TINTA, 'gris': GRIS, 'grafito': (92, 90, 92), 'pizarra': (52, 58, 68)}
FUENTE = {'sans': 'arial', 'fuerte': 'arialbd', 'mono': 'consola', 'serif': 'GARA', 'italica': 'GARAIT'}

def degrade(w, h, tono):
    """Fondo de estudio: luz suave atrás, piso y horizonte. 'negro' deja solo una luz baja; 'papel' es el de los videos."""
    if tono == 'papel':                                  # se espeja en cada lámina para que no se note la unión
        a = np.asarray(papel(False).crop((0, 0, W, H))); return Image.fromarray(np.concatenate([a[:, ::-1] if i % 2 else a for i in range(-(-w//W))], 1)[:, :w])
    y, x = np.mgrid[0:h, 0:w].astype('float32'); y /= h; x = x/w
    if tono == 'estudio':
        a, b, piso = np.array((24, 38, 54.)), np.array((112, 128, 142.)), np.array((150, 154, 158.)); luz = np.exp(-(((x-.5)/.42)**2+((y-.62)/.34)**2))[..., None]
        c = a+(b-a)*luz; s = np.clip((y-.80)/.006, 0, 1)[..., None]; f = piso*(.36+.5*np.exp(-((x-.5)/.36)**2))[..., None]*(1-.55*np.clip((y-.8)/.2, 0, 1))[..., None]; c = c*(1-s)+f*s
    else: c = np.array((9, 10, 13.))+np.array((34, 40, 50.))*np.exp(-(((x-.5)/.5)**2+((y-.86)/.2)**2))[..., None]
    c = c+np.random.default_rng(2).normal(0, 1.6, (h, w, 1)); return Image.fromarray(c.clip(0, 255).astype('uint8'))

def emblema(t, trazo=0):
    """El logo en grande con bordes limpios: el marco se rehace recto con las esquinas medidas; las letras se suavizan. 'trazo' deja solo el contorno."""
    k = 2*t; m = marca(R, k); a = np.asarray(m) > 128; fila = a[k//2]; x = int(np.argmax(fila)); g = int(np.argmax(~fila[x:])); v = [(px*k, py*k) for px, py in vertices(R)][:8]; cx, cy = (sum(z)/8 for z in zip(*v)); ap = cx-x
    esc = lambda q: [(cx+(px-cx)*q, cy+(py-cy)*q) for px, py in v]; aro, hueco, dentro = (Image.new('L', (k, k)) for _ in range(3))
    ImageDraw.Draw(aro).polygon(esc(1), fill=255); ImageDraw.Draw(hueco).polygon(esc(1-g/ap), fill=255); ImageDraw.Draw(dentro).polygon(esc(1-g/ap*1.25), fill=255)
    out = ImageChops.lighter(ImageChops.subtract(aro, hueco), ImageChops.darker(m, dentro)).filter(ImageFilter.GaussianBlur(k/170)).point(lambda z: max(0, min(255, int((z-128)*9+128))))
    if trazo: b = trazo*2+1; out = ImageChops.subtract(out, out.filter(ImageFilter.MinFilter(b if b % 2 else b+1)))
    return out.resize((t, t), Image.LANCZOS)

def ancho(s, f, aire): return sum(f.getlength(c) for c in s)+aire*max(0, len(s)-1)

def renglon(im, s, x, y, f, color, aire, ancla):
    """Un renglón con espacio entre letras. Lo que va entre *asteriscos* sale en rojo."""
    limpio = s.replace('*', ''); x -= {'l': 0, 'm': ancho(limpio, f, aire)/2, 'r': ancho(limpio, f, aire)}[ancla]; d = ImageDraw.Draw(im); rojo = False
    for c in s:
        if c == '*': rojo = not rojo; continue
        d.text((x, y), c, font=f, fill=(COLOR['granate'] if color == TINTA else VIVO) if rojo else color, anchor='ls'); x += f.getlength(c)+aire

def partir(s, f, aire, maximo):
    out = []
    for p in s.split('\n'):
        r = ''
        for w in p.split():
            if r and ancho((r+' '+w).replace('*', ''), f, aire) > maximo: out.append(r); r = w
            else: r = (r+' '+w).strip()
        out.append(r)
    return out

def capa(im, c, avisos):
    k = c['tipo']; L = c.get('lamina', 1); x0 = (L-1)*W; n = c.get('ocupa', 1); col = COLOR[c.get('color', 'claro')]
    if k == 'fondo': im.paste(degrade(n*W, H, c['tono']), (x0, 0))
    elif k == 'foto':
        x, y, w, h = c.get('caja', [0, 0, n*W, H]); src = Image.open(R/c['archivo']).convert('RGB'); f = recorte(src, *c.get('centro', [.5, .5]), c.get('ancho', 1), w, h)
        f = ImageEnhance.Brightness(ImageEnhance.Contrast(ImageEnhance.Color(f).enhance(c.get('saturacion', .9))).enhance(c.get('contraste', 1.05))).enhance(c.get('luz', 1)); m = np.ones((h, w), 'float32')
        for lado, largo in c.get('funde', {}).items():
            r = {'arriba': np.arange(h)[:, None], 'abajo': np.arange(h)[::-1][:, None], 'izquierda': np.arange(w)[None, :], 'derecha': np.arange(w)[::-1][None, :]}[lado]; u = np.clip(r/largo, 0, 1); m = m*u*u*(3-2*u)
        im.paste(f, (x0+x, y), Image.fromarray((m*255).astype('uint8')))
        real = min(src.width*c.get('ancho', 1), src.height*w/h); w/real > 1.7 and avisos.append(f"{c['archivo']}: ampliada {w/real:.1f} veces, puede verse blanda")
    elif k == 'velo':                                    # sombra gradual para que el texto se lea
        y, x = np.mgrid[0:H, 0:n*W].astype('float32'); q = c.get('largo', 1); u = {'arriba': 1-y/H/q, 'abajo': 1-(H-y)/H/q, 'derecha': 1-(n*W-x)/W/q, 'izquierda': 1-x/W/q, 'todo': np.ones_like(x)}[c['desde']]; u = np.clip(u, 0, 1); u = u*u*(3-2*u)*c.get('fuerza', .8)
        im.paste(COLOR[c['color']] if 'color' in c else (8, 11, 17), (x0, 0, x0+n*W, H), Image.fromarray((u*255).astype('uint8')))
    elif k in ('texto', 'lista'):
        t = c['tam']; f = letra(FUENTE[c.get('fuente', 'sans')], t); aire = c.get('aire', 0)*t; an = c.get('ancla', 'l'); x = c.get('x', {'l': 88, 'm': W//2, 'r': W-88}[an]); y = c['y']; sal = c.get('salto', 1.35)*t
        ren = c['items'] if k == 'lista' else partir(c['texto'], f, aire, c.get('maximo', W-176))
        for i, s in enumerate(ren):
            a = ancho(s.replace('*', ''), f, aire); izq = x-{'l': 0, 'm': a/2, 'r': a}[an]
            if n == 1 and (izq < 60 or izq+a > W-60 or y+i*sal > H-50): avisos.append(f'lámina {L}: "{s}" queda muy cerca del borde')
            renglon(im, s, x0+x, y+i*sal, f, col, aire, an)
            if k == 'lista' and i == c.get('punto', 0): r = t*.34; cx = x0+(izq-t*1.05 if an == 'l' else izq+a+t*1.05); cy = y+i*sal-t*.33; ImageDraw.Draw(im).ellipse((cx-r, cy-r, cx+r, cy+r), fill=VIVO)
    elif k == 'logo':
        t = c['tam']; m = emblema(t, c.get('trazo', 0)) if t >= 90 else marca(R, t); m = m.point(lambda v: int(v*c.get('opacidad', 1))); x, y = x0+c['x']-t//2, c['y']-t//2; im.paste(col, (x, y, x+t, y+t), m)
    elif k == 'linea': x1, y1, x2, y2 = c['puntos']; ImageDraw.Draw(im).line((x0+x1, y1, x0+x2, y2), fill=col, width=c.get('grosor', 2))
    elif k == 'dibujo':                                  # el dibujo se arma en grande para que la línea siga fina
        tr = []; real = editorial.trazar; dibujos.trazar = editorial.trazar = lambda _i, q, alto, t, e: tr.extend(q)
        try: editorial.DIBUJOS[c['nombre']](Image.new('RGB', (1080, 1920)), 30, {'_oscuro': False, **c.get('datos', {})}, R)
        finally: dibujos.trazar = editorial.trazar = real
        e = c['escala']; g = c.get('grosor', 1.25); w, h = int(1080*e), int(640*e); m = lineas([([(px*e, py*e) for px, py in p], u, a*g, al) for p, u, a, al in tr], w, h); x, y = x0+c.get('x', 0), c['y']
        if c.get('brillo'): im.paste((255, 214, 170), (x, y, x+w, y+h), m.filter(ImageFilter.GaussianBlur(16)).point(lambda v: min(255, int(v*c['brillo']))))
        im.paste(col, (x, y, x+w, y+h), m)
    else: raise ValueError(f'capa desconocida: {k}')

def numeros(s): return set(re.findall(r'\d+(?:[.,]\d+)*', s))

def revisar(r, texto):
    """Cada cifra tiene que estar en los datos verificados y cada imagen, habilitada en fuentes.csv."""
    ok = {'1', '2', '3'}; mal = []
    for f in r['datos']: ok |= set(json.loads((R/f).read_text(encoding='utf-8'))['numeros_permitidos'])
    t = ' '.join(' '.join(c.get('items', []))+' '+c.get('texto', '') for c in r['capas'])+' '+texto.replace('MG3', '')
    if d := numeros(t)-ok: mal.append('ERROR: cifras sin verificar: '+', '.join(sorted(d)))
    f = {l.split(',')[0]: l.rsplit(',', 1)[-1] for l in (R/'2-banco/fuentes.csv').read_text(encoding='utf-8').splitlines()}
    for a in sorted({Path(c['archivo']).name for c in r['capas'] if 'archivo' in c}):
        if f.get(a) != 'apto': mal.append(f"PENDIENTE: {a}: {f.get(a, 'no figura en fuentes.csv')}")
    if len(texto) > 2200 or len(re.findall(r'#\w', texto)) > 5: mal.append('ERROR: el texto es muy largo o tiene más de 5 hashtags')
    if re.search(r'(?i)\bu\$s|\$|\busd\b|\bpesos\b|\bcuotas?\b|\bbonifica|\bdescuento', t): mal.append('ERROR: menciona precio o condiciones comerciales')
    return mal

def listo(nombre):
    """Lo que impide publicar un carrusel ya producido (lo usa aprobar.py)."""
    d = R/'4-para-aprobar'/nombre; r = json.loads((R/'3-proyectos'/f'{nombre}.json').read_text(encoding='utf-8')); mal = []
    fs = sorted(d.glob('*.jpg'), key=lambda p: int(p.stem))
    if [p.name for p in fs] != [f'{i+1}.jpg' for i in range(r['laminas'])] or not 2 <= len(fs) <= 10: mal.append('faltan o sobran láminas')
    if any(Image.open(p).size != (W, H) for p in fs): mal.append('hay láminas que no son de 1080x1350')
    if not (d/'texto.txt').exists() or (d/'texto.txt').read_text(encoding='utf-8') != r['texto']: mal.append('el texto falta o no coincide con la receta')
    return mal+revisar(r, r['texto'])

def armar(p):
    r = json.loads(Path(p).read_text(encoding='utf-8')); n = r['laminas']; im = Image.new('RGB', (n*W, H)); avisos = []
    for c in r['capas']: capa(im, c, avisos)
    d = R/'4-para-aprobar'/Path(p).stem; d.mkdir(parents=True, exist_ok=True)
    for v in d.glob('*.jpg'): v.unlink()
    for i in range(n): im.crop((i*W, 0, (i+1)*W, H)).save(d/f'{i+1}.jpg', quality=94, subsampling=0)
    (d/'texto.txt').write_text(r['texto'], encoding='utf-8'); print(Path(p).stem, f'{n} láminas'); [print('  ', a) for a in avisos+revisar(r, r['texto'])]
    im.resize((n*W//3, H//3), Image.LANCZOS).save(R/'plan/control'/(Path(p).stem+'.jpg'), quality=90)

if __name__ == '__main__': [armar(p) for p in sys.argv[1:]]

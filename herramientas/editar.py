"""Uso: python herramientas/editar.py 3-proyectos/NOMBRE.json
Arma un Reel 1080x1920 a partir de una lista de escenas y lo deja en 4-para-aprobar.
Si la receta trae "versiones", genera un video por cada una."""
import json, shutil, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import animacion, dinamico
R = Path(__file__).resolve().parent.parent
FF = R/'herramientas/ffmpeg.exe'; FF = str(FF) if FF.exists() else shutil.which('ffmpeg') or sys.exit('Falta FFmpeg: corré python herramientas/preparar.py')
W, H, FPS, X = 1080, 1920, 30, 90      # X = margen izquierdo
ROJO, CRUCE = (214, 0, 28), 0.3        # cruce entre escenas, en segundos

def run(*a): subprocess.run([str(x) for x in a], check=True)
def fuente(t, peso='seguisb'): return ImageFont.truetype(f'C:/Windows/Fonts/{peso}.ttf', t)

def partir(d, txt, f, ancho=840):
    out = []
    for parrafo in txt.split('\n'):
        l = ''
        for p in parrafo.split():
            if l and d.textlength(l+' '+p, font=f) > ancho: out.append(l); l = p
            else: l = (l+' '+p).strip()
        out.append(l)
    return out

def sombra(e):
    """Oscurece solo la zona del texto para no apagar la imagen."""
    y0, y1, f = e.get('y', 640)-60, e.get('y', 640)+620, e.get('oscurecer', .55)
    a = Image.new('L', (1, H)); g = 320
    a.putdata([int(255*(.10+(f-.10)*max(0, min(1, (y-y0+g)/g, (y1+g-y)/g)))) for y in range(H)])
    im = Image.new('RGBA', (W, H), (0, 0, 0, 255)); im.putalpha(a.resize((W, H))); return im

def cuadro(e, t):
    """Textos de la escena en el segundo t, con entrada suave."""
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im); y = e.get('y', 640)
    piezas = []
    if 'texto' in e: piezas.append((e['texto'], fuente(e.get('tam', 92)), 1.12))
    if 'numero' in e:
        k = 1-(1-min(1, max(0, (t-.35)/1.0)))**3
        piezas.append((e['numero'].replace('#', f"{e['hasta']*k:.{e.get('dec',0)}f}".replace('.', ',')), fuente(230), 1.1))
    if 'chico' in e: piezas.append((e['chico'], fuente(48, 'segoeui'), 1.35))
    for i, (txt, f, inter) in enumerate(piezas):
        k = 1-(1-min(1, max(0, (t-.2-i*.22)/.45)))**3
        for l in partir(d, txt, f):
            d.text((X, y+(1-k)*50), l, font=f, fill=(255, 255, 255, int(255*k))); y += f.size*inter
        y += 26
    if e.get('boton'):
        k = 1-(1-min(1, max(0, (t-.8)/.4)))**3; f = fuente(50); w = d.textlength(e['boton'], font=f)
        d.rounded_rectangle((X, y+20, X+w+90, y+130), 55, fill=ROJO+(int(255*k),))
        d.text((X+45, y+75), e['boton'], font=f, fill=(255, 255, 255, int(255*k)), anchor='lm')
    if e.get('legal'): d.text((X, 1520), e['legal'], font=fuente(32, 'segoeui'), fill=(40, 36, 32, 255) if e.get('legal_oscuro') else (255, 255, 255, 230))
    return im

def escena_animada(i, e, tmp):
    """Dibuja la escena cuadro por cuadro y se la pasa directo a FFmpeg."""
    out = Path(tmp)/f'{i}.mp4'; dur = e['dur']; fijo = None
    p = subprocess.Popen([FF, '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264',
                          '-preset', 'veryfast', '-crf', '14', '-pix_fmt', 'yuv420p', str(out)], stdin=subprocess.PIPE)
    for n in range(round(dur*FPS)):
        t = n/FPS; txt = fijo or cuadro(e, 9 if i == 0 else t)
        if t > 1.8 or i == 0: fijo = txt      # el texto ya terminó de entrar
        im = animacion.dibujar(e['animacion'], t, dur); im.alpha_composite(txt); p.stdin.write(im.convert('RGB').tobytes())
    p.stdin.close()
    if p.wait(): raise RuntimeError(f'FFmpeg falló en la escena {i}')
    return out

def escena(a):
    if 'animacion' in a[1]: return escena_animada(*a)
    i, e, tmp = a; fondo = sombra(e); t0 = 9 if i == 0 else 0   # el gancho se lee desde el primer cuadro
    tmp = Path(tmp); dur = e['dur']; carp = tmp/f's{i}'; carp.mkdir()
    for n in range(min(50, round(dur*FPS))): Image.alpha_composite(fondo, cuadro(e, t0+n/FPS)).save(carp/f'{n:04d}.png', compress_level=1)
    src = R/e['clip']; out = tmp/f'{i}.mp4'
    if src.suffix.lower() in ('.jpg', '.png'):
        ent = ['-loop', 1, '-framerate', FPS, '-t', dur, '-i', src]
        z = e.get('foco', .5)
        base = f"scale=-2:{H},crop={W}+80:{H}:(iw-ow)*{z}:0,crop={W}:{H}:x='80*t/{dur}':y=0"
    else:
        ent = ['-ss', e.get('desde', 0), '-t', dur*e.get('vel', 1), '-i', src]
        base = f"setpts=PTS/{e.get('vel',1)},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}"
    run(FF, '-v', 'error', '-y', *ent, '-framerate', FPS, '-i', carp/'%04d.png', '-filter_complex',
        f"[0:v]{base},fps={FPS},eq=contrast=1.05:saturation=1.05[b];"
        f"[b][1:v]overlay=eof_action=repeat,setsar=1,format=yuv420p[v]", '-map', '[v]', '-an', '-t', dur,
        '-c:v', 'libx264', '-preset', 'veryfast', '-crf', 16, out)
    return out

def version(c, v):
    """Escenas de una versión: cada escena trae sus cambios bajo el nombre de la versión; false la saca."""
    es = [{**e, **(e.get(v) or {})} for e in c['escenas'] if e.get(v) is not False]
    return {**c, **c['versiones'][v], 'escenas': es}

def main(p):
    p = Path(p); c = json.loads(p.read_text(encoding='utf-8'))
    for v in c.get('versiones') or [None]: producir(version(c, v) if v else c, p.stem+(f'-{v}' if v else ''))

def producir(c, nombre):
    es = c['escenas']; din = c.get('estilo') == 'dinamico'
    faltan = [f for f in [c.get('musica'), c.get('voz'), *(e.get('clip') for e in es), *('1-entrada/marca/logo-mg.png' for e in es if e.get('logo'))] if f and not (R/f).exists()]
    if faltan: sys.exit('Faltan archivos: '+', '.join(faltan))
    if din: return dinamico.producir(c, nombre, R, FF)
    (R/'4-para-aprobar').mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        with ProcessPoolExecutor(6) as ex: vs = list(ex.map(escena, [(i, e, tmp) for i, e in enumerate(es)]))
        ent, fc, ult, t = [], [], '[0:v]', 0
        for v in vs: ent += ['-i', v]
        for i in range(1, len(vs)):
            t += es[i-1]['dur']-CRUCE
            fc.append(f"{ult}[{i}:v]xfade=transition={es[i].get('cruce','fade')}:duration={CRUCE}:offset={t:.3f}[x{i}]"); ult = f'[x{i}]'
        total = t+es[-1]['dur']; n = len(vs)
        ent += ['-stream_loop', -1, '-i', R/c['musica']]
        mus = f"[{n}:a]atrim=0:{total},volume={c.get('vol_musica',.8)},afade=t=out:st={total-1.2}:d=1.2"
        if c.get('voz'):   # la musica baja sola cuando hay voz
            ent += ['-i', R/c['voz']]
            fc += [mus+'[m]', f'[{n+1}:a]highpass=f=80,acompressor,apad,atrim=0:{total},asplit[v1][v2]',
                   '[m][v1]sidechaincompress=threshold=0.03:ratio=8:release=400[m2]', '[m2][v2]amix=normalize=0,loudnorm=I=-14:TP=-1.5[a]']
        else: fc.append(mus+',loudnorm=I=-16:TP=-1.5[a]')
        out = R/'4-para-aprobar'/f'{nombre}.mp4'
        run(FF, '-v', 'error', '-y', *ent, '-filter_complex', ';'.join(fc), '-map', ult, '-map', '[a]', '-t', total, '-c:v', 'libx264',
            '-preset', 'fast', '-crf', 18, '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-ar', 48000, '-b:a', '192k', '-movflags', '+faststart', out)
        run(FF, '-v', 'error', '-y', '-ss', c.get('portada', 1.5), '-i', out, '-frames:v', 1, '-q:v', 2, out.with_suffix('.jpg'))
        if c.get('copy'): out.with_suffix('.txt').write_text(c['copy'], encoding='utf-8')
        if any('guion' in e for e in es):      # texto para grabar la voz, con el segundo en que entra cada frase
            ini = [sum(x['dur']-CRUCE for x in es[:i]) for i in range(n)]
            out.with_name(nombre+'-guion.txt').write_text('\n'.join(f"{a:4.1f}s  {e['guion']}" for a, e in zip(ini, es) if 'guion' in e), encoding='utf-8')
        print(out, f'{total:.1f}s')
if __name__ == '__main__': main(sys.argv[1])

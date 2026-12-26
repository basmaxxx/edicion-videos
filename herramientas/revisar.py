"""Uso: python herramientas/revisar.py NOMBRE [NOMBRE...]   (videos de 4-para-aprobar, sin .mp4)
Controla formato, sonido, textos, datos y licencias. Termina con error si algo no se puede publicar."""
import csv, json, re, subprocess, sys
from pathlib import Path
from editar import R, FF, CRUCE, version
from dinamico import normalizar, LOGO

def receta(nombre):
    for p in sorted((R/'3-proyectos').glob('*.json'), key=lambda p: -len(p.stem)):
        if nombre == p.stem or nombre.startswith(p.stem+'-'):
            c = json.loads(p.read_text(encoding='utf-8')); v = nombre[len(p.stem)+1:]
            if c.get('versiones') and v not in c['versiones'] or v and not c.get('versiones'): continue
            c = version(c, v) if v else c
            return normalizar(c) if c.get('estilo') else c
    raise SystemExit(f'{nombre}: no encuentro su receta')

def licencias(c):
    with open(R/'2-banco/fuentes.csv', encoding='utf-8') as h: est = {f['archivo']: f['estado'] for f in csv.DictReader(h)}
    out = []
    for f in {*filter(None, [c.get('musica')]), *(e[k] for e in c['escenas'] for k in ('clip', 'foto') if e.get(k)), *(LOGO for e in c['escenas'] if e.get('logo') or e.get('firma') or e.get('dibujo') == 'octogono')}:   # sin 'musica' suena la pista propia
        e = est.get(Path(f).name) or ('apto' if f.startswith('1-entrada/videos/') else 'sin registrar en fuentes.csv')
        if e != 'apto': out.append(f'{Path(f).name}: {e}')
    return out

def revisar(nombre):
    if (R/'4-para-aprobar'/nombre).is_dir(): from carrusel import listo; return listo(nombre), []
    err, avi = [], []; c = receta(nombre); v = R/'4-para-aprobar'/f'{nombre}.mp4'
    if not v.exists(): return [f'falta {v.name}'], []
    s = subprocess.run([FF, '-hide_banner', '-i', str(v), '-af', 'volumedetect', '-vf', 'blackdetect=d=0.3', '-f', 'null', '-'], capture_output=True, text=True, errors='replace').stderr
    h, m, x = re.search(r'Duration: (\d+):(\d+):([\d.]+)', s).groups(); dur = int(h)*3600+int(m)*60+float(x)
    if not 3 <= dur <= 179: err.append(f'dura {dur:.0f} s')
    if '1080x1920' not in s: err.append('no es 1080x1920')
    if 'h264' not in s or 'aac' not in s: err.append('no es H.264 con AAC')
    if 'black_start' in s: err.append('tiene tramos en negro')
    if float(re.search(r'mean_volume: (-?[\d.]+)', s)[1]) < -30: err.append('casi no tiene sonido')
    if v.stat().st_size > 300e6: err.append('pesa más de 300 MB')
    copy = c.get('copy', ''); txt = v.with_suffix('.txt')
    if not copy or not txt.exists() or txt.read_text(encoding='utf-8') != copy: err.append('el texto para publicar falta o no coincide con la receta')
    if len(copy) > 2200: err.append('el texto pasa los 2.200 caracteres')
    if len(re.findall(r'#\w', copy)) > 5: err.append('más de 5 hashtags')
    todo = copy+' '+' '.join(str(e.get(k, '')) for e in c['escenas'] for k in ('texto', 'chico', 'guion', 'boton', 'legal'))
    if re.search(r'(?i)\bu\$s|\$|\busd\b|\bpesos\b|\bcuotas?\b|\bbonifica|\bdescuento', todo): err.append('menciona precio o condiciones comerciales')
    ok = {n for p in (R/'datos').glob('*.json') for n in json.loads(p.read_text(encoding='utf-8'))['numeros_permitidos']}
    nums = set(re.findall(r'\d+(?:[.,]\d+)*', re.sub(r'#\w+', '', todo)))
    for e in c['escenas']:
        nums |= {f'{v:,}'.replace(',', '.') for _, v in e.get('barras', [])} | {x for x, _ in e.get('barras', [])}
        if e.get('contador'): nums.add(f"{e['contador']['a']:,}".replace(',', '.'))
        if 'numero' in e: nums |= {f"{e['hasta']:.{e.get('dec', 0)}f}".replace('.', ',')}
    if nums-ok: err.append('números sin respaldo en datos/: '+', '.join(sorted(nums-ok)))
    for i, e in enumerate(c['escenas'], 1):
        libre = e['dur']-CRUCE
        if c.get('estilo'):                # la frase puede seguir hasta la próxima escena con guion
            sig = next((j for j in range(i, len(c['escenas'])) if c['escenas'][j].get('guion')), len(c['escenas'])); libre = sum(x['dur'] for x in c['escenas'][i-1:sig])
        w = len(e.get('guion', '').split())/libre
        if w > 3: avi.append(f'escena {i}: el guion va a {w:.1f} palabras por segundo')
    avi += ['no se puede aprobar todavía, '+x for x in licencias(c)]
    (R/'plan/control').mkdir(parents=True, exist_ok=True)
    subprocess.run([FF, '-v', 'error', '-y', '-i', str(v), '-vf', f'fps=12/{dur},scale=270:-1,tile=6x2', '-frames:v', '1', str(R/'plan/control'/f'{nombre}.jpg')], check=True)
    return err, avi

if __name__ == '__main__':
    mal = 0
    for n in sys.argv[1:] or sys.exit(__doc__):
        e, a = revisar(n); mal += bool(e); print(f"{'ERROR' if e else 'OK   '} {n}")
        for x in e: print('   error:', x)
        for x in a: print('   aviso:', x)
    sys.exit(bool(mal))

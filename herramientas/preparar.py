"""Deja lista una copia nueva: FFmpeg, clips aptos de 2-banco/fuentes.csv y música base. Se puede correr más de una vez."""
import csv, hashlib, io, re, subprocess, sys, urllib.request, zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
R = Path(__file__).resolve().parent.parent
URL = 'https://github.com/GyanD/codexffmpeg/releases/download/9.1/ffmpeg-9.1-essentials_build.zip'
SHA = 'b9bbbb3acece000cbeec994f856649354e52c773807841e78908374b24d658fd'

def bajar(u):
    with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=120) as r: return r.read()

def ffmpeg():
    if (R/'herramientas/ffmpeg.exe').exists(): return 'FFmpeg: ya estaba'
    b = bajar(URL)
    if hashlib.sha256(b).hexdigest() != SHA: raise SystemExit('FFmpeg: el archivo no coincide con el hash esperado')
    z = zipfile.ZipFile(io.BytesIO(b))
    for n in z.namelist():
        if n.endswith(('ffmpeg.exe', 'ffprobe.exe')): (R/'herramientas'/Path(n).name).write_bytes(z.read(n))
    return 'FFmpeg: instalado'

def clip(f):
    o = R/'2-banco/pexels'/f['archivo']; m = re.search(r'pexels\.com/video/(\d+)', f['origen'])
    if o.exists(): return f'{o.name}: ya estaba'
    b = bajar(f'https://www.pexels.com/download/video/{m[1]}/')
    if b[4:8] != b'ftyp': raise SystemExit(f'{o.name}: la descarga no es un video')
    o.write_bytes(b); return f'{o.name}: descargado'

if __name__ == '__main__':
    for d in ('1-entrada/videos', '1-entrada/voz', '1-entrada/marca', '2-banco/pexels', '2-banco/musica', '4-para-aprobar', '5-publicado'): (R/d).mkdir(parents=True, exist_ok=True)
    with open(R/'2-banco/fuentes.csv', encoding='utf-8') as h: fs = [f for f in csv.DictReader(h) if f['estado'] == 'apto' and 'pexels.com' in f['origen']]
    with ThreadPoolExecutor(4) as ex:
        ts = [ex.submit(ffmpeg)]+[ex.submit(clip, f) for f in fs]
        for t in ts: print(t.result())
    if not (R/'2-banco/musica/base-propia.wav').exists(): subprocess.run([sys.executable, str(R/'herramientas/musica.py')], check=True)
    print('Listo')

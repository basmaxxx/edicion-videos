"""Aprueba videos y carruseles para que se publiquen solos. Lo usa la persona, o Claude solo cuando la persona aprobó ese video y esa fecha.
  python herramientas/aprobar.py                                    muestra lo pendiente y pregunta uno por uno
  python herramientas/aprobar.py NOMBRE "2027-01-05 19:30"          aprueba uno
  python herramientas/aprobar.py --quitar NOMBRE                    anula una aprobación
  python herramientas/aprobar.py --publicado NOMBRE ENLACE          registra uno que se subió a mano, para que no se repita
  python herramientas/aprobar.py --toca                             dice cuál sale hoy, si el archivo sigue igual, y cuáles quedaron atrasados
  python herramientas/aprobar.py --mover NOMBRE "2027-01-31 20:00"  cambia la fecha de uno aprobado, sin volver a aprobar el archivo
  python herramientas/aprobar.py --calendario                       lista lo aprobado por fecha"""
import hashlib, json, os, shutil, sys
from datetime import datetime, timedelta
from revisar import R, receta, licencias, revisar
ESTADO = R/'plan/publicaciones.json'

def leer(): return json.loads(ESTADO.read_text(encoding='utf-8')) if ESTADO.exists() else {}
def guardar(d):
    ESTADO.parent.mkdir(exist_ok=True); t = ESTADO.with_suffix('.tmp')
    t.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding='utf-8'); os.replace(t, ESTADO)
def huella(nombre):
    """Identifica el video y el texto exactos que se aprobaron."""
    b = R/'4-para-aprobar'/nombre
    if b.is_dir(): return hashlib.sha256(b'|'.join(p.name.encode()+p.read_bytes() for p in sorted(b.iterdir()))).hexdigest()   # carrusel
    return hashlib.sha256(b.with_name(nombre+'.mp4').read_bytes()+b'|'+b.with_name(nombre+'.txt').read_bytes()).hexdigest()

def cerca(d, nombre, f): return any(abs(datetime.fromisoformat(x['fecha'])-f) < timedelta(hours=3) for n, x in d.items() if n != nombre and x['estado'] == 'aprobado')
def cola(d): return sorted((datetime.fromisoformat(x['fecha']), n) for n, x in d.items() if x['estado'] == 'aprobado')

def toca(ahora=None):
    """Como mucho uno por día: el aprobado para hoy cuya hora ya llegó, y solo si el archivo es el que se aprobó."""
    d = leer(); t = ahora or datetime.now(); hoy = [(f, n) for f, n in cola(d) if f.date() == t.date()]
    for f, n in cola(d):
        if f.date() < t.date(): print(f'ATRASADO: {n}, era para el {f:%d/%m %H:%M}')
    ult = max((datetime.fromisoformat(x['publicado_el']) for x in d.values() if x.get('publicado_el')), default=None)
    if not hoy: print('HOY: nada'); return
    f, n = hoy[0]
    if t < f-timedelta(minutes=5): print(f'HOY: todavía no, {n} sale a las {f:%H:%M}')
    elif not 9 <= t.hour < 23: print(f'NO PUBLICAR: {n}, fuera de horario (9 a 23)')
    elif ult and t-ult < timedelta(hours=20): print(f'NO PUBLICAR: {n}, salió otro hace menos de 20 horas')
    elif huella(n) != d[n]['huella']: print(f'NO PUBLICAR: {n}, el video o el texto cambiaron después de la aprobación')
    else: print(f'HOY: {n}')

def mover(nombre, fecha):
    f = datetime.fromisoformat(fecha); d = leer()
    if d.get(nombre, {}).get('estado') != 'aprobado': sys.exit('No está aprobado')
    if f <= datetime.now(): sys.exit('La fecha tiene que ser futura')
    if cerca(d, nombre, f): sys.exit('Hay otra publicación a menos de 3 horas')
    d[nombre]['fecha'] = f.isoformat(timespec='minutes'); guardar(d); print(f'Movido: {nombre}, sale el {f:%d/%m a las %H:%M}')

def problemas(nombre):
    if (R/'4-para-aprobar'/nombre).is_dir(): from carrusel import listo; return listo(nombre)
    e, _ = revisar(nombre); return e+licencias(receta(nombre))

def aprobar(nombre, fecha):
    f = datetime.fromisoformat(fecha); d = leer()
    if f <= datetime.now(): sys.exit('La fecha tiene que ser futura')
    if d.get(nombre, {}).get('estado') in ('publicado', 'publicando'): sys.exit(f'{nombre} ya se publicó')
    if cerca(d, nombre, f): sys.exit('Hay otra publicación a menos de 3 horas')
    if p := problemas(nombre): sys.exit(f'{nombre} no se puede aprobar: '+'; '.join(p))
    d[nombre] = {'estado': 'aprobado', 'fecha': f.isoformat(timespec='minutes'), 'huella': huella(nombre), 'aprobado_el': datetime.now().isoformat(timespec='seconds')}
    guardar(d); print(f'Aprobado: {nombre}, sale el {f:%d/%m a las %H:%M}')

def publicado(nombre, enlace):
    d = leer()
    if d.get(nombre, {}).get('estado') in ('publicado', 'publicando'): sys.exit(f'{nombre} ya figura como publicado')
    if not enlace.startswith('https://www.instagram.com/'): sys.exit('El enlace tiene que ser de Instagram')
    t = datetime.now()
    d[nombre] = {**d.get(nombre, {}), 'estado': 'publicado', 'fecha': t.isoformat(timespec='minutes'), 'huella': huella(nombre), 'publicado_el': t.isoformat(timespec='seconds'), 'via': 'Chrome', 'enlace': enlace}
    guardar(d)
    if (R/'4-para-aprobar'/nombre).is_dir(): shutil.copytree(R/'4-para-aprobar'/nombre, R/'5-publicado'/nombre, dirs_exist_ok=True)
    else:
        for s in ('.mp4', '.jpg', '.txt'): shutil.copy2(R/'4-para-aprobar'/(nombre+s), R/'5-publicado')
    p = R/'plan/temas.csv'
    if p.exists(): p.write_bytes(p.read_bytes().replace(f'producido,{nombre}'.encode(), f'publicado,{nombre}'.encode()))
    print('Registrado:', nombre)

def main(a):
    if a[:1] == ['--publicado'] and len(a) == 3: publicado(*a[1:]); return
    if a == ['--toca']: toca(); return
    if a == ['--calendario']: print(*(f'{f:%Y-%m-%d %H:%M}  {n}' for f, n in cola(leer())), sep='\n'); return
    if a[:1] == ['--mover'] and len(a) == 3: mover(*a[1:]); return
    if a[:1] == ['--quitar']:
        d = leer()
        if d.get(a[1], {}).get('estado') != 'aprobado': sys.exit('No está aprobado')
        del d[a[1]]; guardar(d); print('Aprobación anulada'); return
    if len(a) == 2: aprobar(*a); return
    if a: sys.exit(__doc__)
    d = leer()
    for v in sorted((R/'4-para-aprobar').glob('*.mp4')):
        if v.stem in d: print(f"{v.stem}: {d[v.stem]['estado']} ({d[v.stem]['fecha']})"); continue
        if p := problemas(v.stem): print(f'{v.stem}: todavía no se puede. '+'; '.join(p)); continue
        print(f"\n{v}\n{v.with_suffix('.txt').read_text(encoding='utf-8')}\n")
        r = input('Fecha y hora para publicarlo (AAAA-MM-DD HH:MM), o Enter para dejarlo pendiente: ').strip()
        if r: aprobar(v.stem, r)
if __name__ == '__main__': main(sys.argv[1:])

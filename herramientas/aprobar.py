"""Aprueba videos para que se publiquen solos. Lo usa la persona, o Claude solo cuando la persona aprobó ese video y esa fecha.
  python herramientas/aprobar.py                                    muestra lo pendiente y pregunta uno por uno
  python herramientas/aprobar.py NOMBRE "2027-01-05 19:30"          aprueba uno
  python herramientas/aprobar.py --quitar NOMBRE                    anula una aprobación"""
import hashlib, json, os, sys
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
    return hashlib.sha256(b.with_name(nombre+'.mp4').read_bytes()+b'|'+b.with_name(nombre+'.txt').read_bytes()).hexdigest()

def problemas(nombre):
    e, _ = revisar(nombre); return e+licencias(receta(nombre))

def aprobar(nombre, fecha):
    f = datetime.fromisoformat(fecha); d = leer()
    if f <= datetime.now(): sys.exit('La fecha tiene que ser futura')
    if d.get(nombre, {}).get('estado') in ('publicado', 'publicando'): sys.exit(f'{nombre} ya se publicó')
    if any(abs(datetime.fromisoformat(x['fecha'])-f) < timedelta(hours=3) for n, x in d.items() if n != nombre and x['estado'] == 'aprobado'): sys.exit('Hay otra publicación a menos de 3 horas')
    if p := problemas(nombre): sys.exit(f'{nombre} no se puede aprobar: '+'; '.join(p))
    d[nombre] = {'estado': 'aprobado', 'fecha': f.isoformat(timespec='minutes'), 'huella': huella(nombre), 'aprobado_el': datetime.now().isoformat(timespec='seconds')}
    guardar(d); print(f'Aprobado: {nombre}, sale el {f:%d/%m a las %H:%M}')

def main(a):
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

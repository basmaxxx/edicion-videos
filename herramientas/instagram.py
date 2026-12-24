"""Conexión con Instagram por la API oficial (con inicio de sesión de Facebook).
  python herramientas/instagram.py conectar     guarda el acceso, cifrado para este usuario de Windows
  python herramientas/instagram.py publicar     publica lo aprobado cuya hora ya llegó
  python herramientas/instagram.py medir        guarda los resultados en plan/resultados.csv
Solo publica lo que figura como aprobado y no cambió desde la aprobación."""
import csv, ctypes, getpass, json, os, shutil, sys, time, urllib.error, urllib.parse, urllib.request
from ctypes import wintypes
from datetime import datetime, timedelta
from pathlib import Path
from aprobar import R, leer, guardar, huella, problemas
API = 'https://graph.facebook.com/v27.0'; SUBIDA = 'https://rupload.facebook.com/'; ESPERA = 20
CRED = Path.home()/'.edicion-videos/instagram.bin'
MARGEN = timedelta(hours=12)      # si la PC estuvo apagada más que esto, no publica tarde: avisa
METRICAS = ['views', 'reach', 'shares', 'saved', 'likes', 'comments', 'ig_reels_avg_watch_time']

class Blob(ctypes.Structure): _fields_ = [('n', wintypes.DWORD), ('p', ctypes.POINTER(ctypes.c_char))]
def dpapi(b, cifrar):
    e, s = Blob(len(b), ctypes.create_string_buffer(b, len(b))), Blob()
    f = getattr(ctypes.windll.crypt32, 'CryptProtectData' if cifrar else 'CryptUnprotectData')
    if not f(ctypes.byref(e), None, None, None, None, 0, ctypes.byref(s)): raise OSError('Windows no pudo cifrar o leer el acceso')
    try: return ctypes.string_at(s.p, s.n)
    finally: ctypes.windll.kernel32.LocalFree(s.p)
def acceso():
    if not CRED.exists(): sys.exit('Instagram no está conectado: corré python herramientas/instagram.py conectar')
    return json.loads(dpapi(CRED.read_bytes(), False))

def pedir(url, token, metodo='GET', datos=None, cuerpo=None, cab=None):
    if datos and metodo == 'GET': url += '?'+urllib.parse.urlencode(datos)
    elif datos: cuerpo = urllib.parse.urlencode(datos).encode()
    r = urllib.request.Request(url, data=cuerpo, method=metodo, headers={'Authorization': f'OAuth {token}', **(cab or {})})
    try:
        with urllib.request.urlopen(r, timeout=300) as h: return json.loads(h.read())
    except urllib.error.HTTPError as e:
        try: m = json.loads(e.read()); m = m.get('error', {}).get('message') or m.get('debug_info', {}).get('message') or str(m)
        except ValueError: m = 'sin detalle'
        raise RuntimeError(f'Instagram respondió {e.code}: {m}') from None

def conectar():
    print('Pegá los datos de tu app de Meta. No se muestran en pantalla.')
    t = getpass.getpass('Token de usuario: ').strip(); i = input('ID de la app: ').strip(); s = getpass.getpass('Clave secreta de la app: ').strip()
    largo = pedir(API+'/oauth/access_token', t, datos={'grant_type': 'fb_exchange_token', 'client_id': i, 'client_secret': s, 'fb_exchange_token': t})['access_token']
    ps = [p for p in pedir(API+'/me/accounts', largo, datos={'fields': 'name,access_token,instagram_business_account{id,username}'})['data'] if p.get('instagram_business_account')]
    if not ps: sys.exit('No encontré una página de Facebook con Instagram profesional vinculado')
    for k, p in enumerate(ps): print(k, p['instagram_business_account']['username'], '-', p['name'])
    p = ps[int(input('Número de la cuenta: ')) if len(ps) > 1 else 0]; c = p['instagram_business_account']
    CRED.parent.mkdir(exist_ok=True); CRED.write_bytes(dpapi(json.dumps({'token': p['access_token'], 'ig': c['id'], 'usuario': c['username']}).encode(), True))
    print('Conectado a @'+c['username'])

def estado_de(cont, tk): return pedir(f'{API}/{cont}', tk, datos={'fields': 'status_code'})['status_code']

def subir(n, x, a, d):
    v = R/'4-para-aprobar'/f'{n}.mp4'; tk = a['token']
    c = pedir(f"{API}/{a['ig']}/media", tk, 'POST', {'media_type': 'REELS', 'upload_type': 'resumable', 'caption': v.with_suffix('.txt').read_text(encoding='utf-8')})
    if not c['uri'].startswith(SUBIDA): raise RuntimeError('dirección de subida inesperada')
    x['contenedor'] = c['id']; guardar(d)
    pedir(c['uri'], tk, 'POST', cuerpo=v.read_bytes(), cab={'offset': '0', 'file_size': str(v.stat().st_size), 'Content-Type': 'application/octet-stream'})
    for _ in range(30):
        e = estado_de(c['id'], tk)
        if e == 'FINISHED': break
        if e in ('ERROR', 'EXPIRED'): raise RuntimeError(f'Instagram no pudo procesar el video ({e})')
        time.sleep(ESPERA)
    else: raise RuntimeError('Instagram tardó demasiado en procesar el video')
    x['estado'] = 'publicando'; guardar(d)      # desde acá nunca se reintenta solo, para no duplicar
    x['media'] = pedir(f"{API}/{a['ig']}/media_publish", tk, 'POST', {'creation_id': c['id']})['id']
    x['estado'] = 'publicado'; x['publicado_el'] = datetime.now().isoformat(timespec='seconds'); guardar(d)
    for s in ('.mp4', '.jpg', '.txt'):
        if v.with_suffix(s).exists(): shutil.copy2(v.with_suffix(s), R/'5-publicado')

def publicar():
    d = leer(); ahora = datetime.now(); mal = 0
    for n, x in d.items():
        if x['estado'] == 'publicando':      # se cortó justo al publicar: se consulta, no se repite
            x['estado'] = 'publicado' if estado_de(x['contenedor'], acceso()['token']) == 'PUBLISHED' else 'revisar a mano'; guardar(d); print(n, x['estado']); mal += x['estado'] != 'publicado'
    for n, x in sorted(d.items(), key=lambda k: k[1]['fecha']):
        f = datetime.fromisoformat(x['fecha'])
        if x['estado'] != 'aprobado' or f > ahora: continue
        if ahora-f > MARGEN: x['estado'] = 'vencido'; guardar(d); print(f'{n}: pasó su horario, hay que aprobar una fecha nueva'); mal = 1; continue
        if not (R/'4-para-aprobar'/f'{n}.mp4').exists() or huella(n) != x['huella']: x['estado'] = 'cambió'; guardar(d); print(f'{n}: cambió después de la aprobación, no se publica'); mal = 1; continue
        if p := problemas(n): print(f'{n}: no se publica. '+'; '.join(p)); mal = 1; continue
        try: subir(n, x, acceso(), d); print(f'{n}: publicado')
        except (RuntimeError, OSError, KeyError) as e:
            mal = 1; x['error'] = str(e); x['intentos'] = x.get('intentos', 0)+1
            if x['estado'] == 'aprobado' and x['intentos'] >= 3: x['estado'] = 'error'
            guardar(d); print(f'{n}: {e}')
        break      # como mucho uno por corrida
    return mal

def medir():
    if not CRED.exists(): return 0      # todavía sin conectar: no hay nada que medir
    a = acceso(); fs = []; d = leer()
    if any(x['estado'] == 'publicado' and not x.get('media') and x.get('enlace') for x in d.values()):      # subidos a mano: se ubican por su enlace
        ids = {m['permalink'].rstrip('/').split('/')[-1]: m['id'] for m in pedir(f"{API}/{a['ig']}/media", a['token'], datos={'fields': 'permalink', 'limit': 100})['data']}
        for x in d.values():
            if x['estado'] == 'publicado' and not x.get('media') and (i := ids.get(x.get('enlace', '').rstrip('/').split('/')[-1])): x['media'] = i
        guardar(d)
    for n, x in d.items():
        if x['estado'] != 'publicado' or not x.get('media'): continue
        f = {'video': n, 'publicado': x['fecha'], 'medido': datetime.now().isoformat(timespec='minutes')}
        for m in METRICAS:
            try: r = pedir(f"{API}/{x['media']}/insights", a['token'], datos={'metric': m})['data']; f[m] = r[0]['values'][0]['value'] if r else ''
            except RuntimeError as e: f[m] = ''; print(n, m, e)
        fs.append(f)
    p = R/'plan/resultados.csv'; nuevo = not p.exists()
    with open(p, 'a', newline='', encoding='utf-8') as h:
        w = csv.DictWriter(h, ['video', 'publicado', 'medido', *METRICAS])
        if nuevo: w.writeheader()
        w.writerows(fs)
    print(len(fs), 'videos medidos')

if __name__ == '__main__':
    f = {'conectar': conectar, 'publicar': publicar, 'medir': medir}.get((sys.argv+[''])[1]) or sys.exit(__doc__)
    if f is not publicar: sys.exit(f())
    t = R/'plan/publicando.lock'      # evita dos publicaciones a la vez
    if t.exists() and time.time()-t.stat().st_mtime < 3600: sys.exit('Ya hay una publicación en curso')
    t.unlink(missing_ok=True); os.close(os.open(t, os.O_CREAT | os.O_EXCL))
    try: r = publicar()
    finally: t.unlink(missing_ok=True)
    sys.exit(r)

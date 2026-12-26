"""Pista original con ritmo, armada a medida de cada Reel (sin derechos de terceros).
Los golpes, barridos y la subida caen en los mismos pulsos que los cortes del video.
Géneros (campo "genero" de la receta): piano, cuerdas, jazz, deep y minimal (línea editorial, en elegante.py); electro, funk, lofi, synthwave, urbano y noticiero."""
import wave
import numpy as np
from scipy.signal import butter, sosfilt
import elegante
SR = 48000

# cuadros de video por pulso: cada género tiene su velocidad (30 cuadros por segundo)
PULSOS = {'electro': 14, 'funk': 16, 'lofi': 21, 'synthwave': 17, 'urbano': 19, 'noticiero': 15, **elegante.PULSOS}
MIDI = lambda n: 440*2**((n-69)/12)

def pista(salida, pulsos, seg, caida=None, cortes=(), golpes=(), reserva=(), genero='electro', avisos=(), variante=0):
    """avisos: pulsos con un sonido corto (mensaje de chat, moneda de videojuego)."""
    if genero not in PULSOS: raise SystemExit(f'No existe el género {genero}. Hay: '+', '.join(PULSOS))
    if genero in elegante.PULSOS: guardar(salida, elegante.componer(pulsos, seg, caida, golpes, genero, variante))
    elif genero == 'electro': electro(salida, pulsos, seg, caida, cortes, golpes, reserva)
    else: banda(salida, pulsos, seg, caida, cortes, golpes, genero, avisos)

def guardar(salida, st):
    st = st*(.89/np.abs(st).max()); f = int(.12*SR); st[-f:] *= np.linspace(1, 0, f)[:, None]
    with wave.open(str(salida), 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st*32767).astype('<i2').tobytes())

def banda(salida, pulsos, seg, caida, cortes, golpes, genero, avisos=()):
    """Los géneros que no son electro: batería, bajo, acordes y melodía propios, con la misma lógica de caída."""
    rng = np.random.default_rng(sum(map(ord, genero))); N = int(pulsos*seg*SR); T = int(pulsos)
    bat, arm, mel, fx = (np.zeros(N) for _ in range(4)); caida = pulsos if caida is None else caida
    t = lambda d: np.arange(int(d*SR))/SR
    def filtro(x, f, tipo, n=2): return sosfilt(butter(n, f, tipo, fs=SR, output='sos'), x)
    def pon(L, p, s, v=1.0):
        i = int(p*seg*SR)
        if i < 0: s = s[-i:]; i = 0
        s = s[:max(0, N-i)]; L[i:i+len(s)] += v*s
    ruido = lambda d: rng.normal(size=int(d*SR))
    env = lambda x, a, c: np.minimum(1, x/a)*np.exp(-x*c)
    def sierra(f, d, corte, c=4, a=.004, desaf=(1,)):    # sierra filtrada: bajo, metales y colchones
        x = t(d); s = sum(2*((f*k*x+j*.37) % 1)-1 for j, k in enumerate(desaf))/len(desaf); return filtro(s, min(corte, 18000), 'lowpass')*env(x, a, c)
    def piano(f, d, c=3.2):                              # piano eléctrico por FM
        x = t(d); return np.sin(2*np.pi*f*x+1.6*np.exp(-x*7)*np.sin(2*np.pi*f*x)+.35*np.exp(-x*16)*np.sin(2*np.pi*f*14*x))*env(x, .003, c)
    def campana(f, d, c=6): x = t(d); return (np.sin(2*np.pi*f*x)+.45*np.sin(2*np.pi*f*2.76*x)*np.exp(-x*9)+.2*np.sin(2*np.pi*f*5.4*x)*np.exp(-x*18))*env(x, .002, c)
    def bombo(d, f0, cae, c): x = t(d); return np.sin(2*np.pi*(f0*x+cae*(1-np.exp(-x*32))))*np.exp(-x*c)+.2*np.exp(-x*240)
    def caja(d, c, tono=190, agudo=6500): x = t(d); return filtro(ruido(d), [900, agudo], 'bandpass')*np.exp(-x*c)+.45*np.sin(2*np.pi*tono*x)*np.exp(-x*c*1.5)
    def plato(d, c, f=7500): x = t(d); return filtro(ruido(d), f, 'highpass')*np.exp(-x*c)
    x = t(1.3); impacto = np.sin(2*np.pi*(36*x+8*(1-np.exp(-x*9))))*np.exp(-x*3)+.3*filtro(ruido(1.3), 1600, 'lowpass')*np.exp(-x*5)
    x = t(.32); barrido = filtro(ruido(.32), [600, 5200], 'bandpass')*np.sin(np.pi*x/.32)**2.5
    x = t(.02); tic = np.sin(2*np.pi*2200*x)*np.exp(-x*260)
    lleno = lambda p: p >= caida                         # antes de la caída suena más despojado
    callado = lambda p: caida-1 <= p < caida             # y justo antes se calla todo

    if genero == 'funk':                                 # bajo saltarín, palmas, guitarra apagada y metales
        B, C, H1, H2 = bombo(.28, 52, 5, 13), caja(.2, 22, 210), plato(.05, 85), plato(.16, 22)
        ac = [(40, (64, 67, 71, 74)), (45, (61, 64, 67, 71))]      # Mi menor 7, La 7
        for p in range(T-1):
            if callado(p): continue
            b, ns = ac[(p//4) % 2]; q = p % 4; v = 1 if lleno(p) else .7
            for k in {0: (0, .75), 1: (.5,), 2: (.25, .5), 3: (.75,)}[q] if lleno(p) else ((0,) if q in (0, 2) else ()): pon(bat, p+k, B, .85*v)
            if q % 2: pon(bat, p, C, .42*v)
            for k in (0, .25, .5, .75): pon(bat, p+k, H2 if k == .5 and q == 3 else H1, .15 if k in (0, .5) else .09)
            for k, n, d in {0: ((0, 0, .5), (.75, 12, .2)), 1: ((.25, 10, .2), (.5, 12, .2)), 2: ((0, 0, .3), (.5, 7, .3)), 3: ((0, 10, .2), (.5, 12, .15), (.75, 11, .15))}[q]: pon(arm, p+k, np.tanh(2.2*sierra(MIDI(b+n), seg*d+.1, 760, 9)), .34)
            if q in (0, 2) or lleno(p):
                for k in ((.5, .75) if q % 2 else (.25, .5)):
                    for n in ns: pon(mel, p+k, filtro(sierra(MIDI(n), .11, 4200, 32), 500, 'highpass'), .075)
            if lleno(p) and q == 0 and (p//4) % 2 == 0:
                for k, d in ((0, .5), (.75, .2), (1.25, .7)):
                    for n in ns: pon(mel, p+k, sierra(MIDI(n), seg*d+.12, 3400, 6, .018, (1, 1.005)), .10)
    elif genero == 'lofi':                               # hip hop tranquilo: piano eléctrico, vinilo y batería con swing
        B, C, H1 = bombo(.36, 48, 4, 10), caja(.24, 19, 180, 3800), plato(.05, 75, 6000); sw = .58
        ac = [(38, (60, 65, 69, 76)), (43, (59, 65, 69, 76)), (36, (59, 64, 67, 74)), (45, (60, 64, 67, 71))]    # ii V I vi
        frase = [81, None, 79, 76, None, 74, 76, None, 79, None, 76, 72, None, 74, None, 76]
        for p in range(T-1):
            if callado(p): continue
            b, ns = ac[(p//2) % 4]; q = p % 4
            if p % 2 == 0:
                for j, n in enumerate(ns): pon(arm, p+j*.02, piano(MIDI(n), seg*2.1, 1.7), .15)
                pon(arm, p, np.sin(2*np.pi*MIDI(b)*t(seg*1.5))*env(t(seg*1.5), .01, 1.8), .42)
            elif lleno(p): pon(arm, p+sw, np.sin(2*np.pi*MIDI(b+7)*t(seg*.5))*env(t(seg*.5), .01, 4), .34)
            if p or not lleno(p):
                if q in (0, 2): pon(bat, p, B, .8)
                if q == 2 and lleno(p): pon(bat, p+sw, B, .55)
                if q % 2: pon(bat, p, C, .36)
                for k in (0, sw): pon(bat, p+k, H1, .13 if k == 0 else .08)
            for j, k in enumerate((0, sw)):
                n = frase[(p*2+j) % 16]
                if n and (lleno(p) or p % 2 == 0): pon(mel, p+k, piano(MIDI(n), .7, 4.5), .15)
        fx += filtro(rng.normal(size=N)*(rng.random(N) > .9996), [900, 7000], 'bandpass')*1.3+filtro(rng.normal(size=N), [300, 3500], 'bandpass')*.006
    elif genero == 'synthwave':                          # años 80: arpegio, bajo en corcheas y caja con eco cortado
        B, H1 = bombo(.3, 48, 6, 10), plato(.06, 60); x = t(.34); C = filtro(ruido(.34), [500, 5500], 'bandpass')*np.where(x < .2, np.exp(-x*5), np.exp(-1-(x-.2)*60))*.8+.5*np.sin(2*np.pi*170*x)*np.exp(-x*18)
        ac = [(45, (69, 72, 76, 81)), (41, (65, 69, 72, 77)), (36, (67, 72, 76, 79)), (43, (67, 71, 74, 79))]   # la m, Fa, Do, Sol
        for p in range(T-1):
            if callado(p): continue
            b, ns = ac[(p//4) % 4]
            for k in (0, .5): pon(arm, p+k, sierra(MIDI(b-(0 if k else 12)), seg*.5, 900 if lleno(p) else 420, 5, .004, (1, 1.004)), .34)
            if p % 4 == 0:
                for n in ns[:3]: pon(arm, p, sierra(MIDI(n-12), seg*4, 1500, .35, .12, (1, 1.007, .993)), .10)
            for j in range(4): pon(mel, p+j*.25, sierra(MIDI(ns[(j+p) % 4]), seg*.3, 3600 if lleno(p) else 1500, 13, .003, (1, 1.006)), .13)
            if lleno(p) or p % 2 == 0: pon(bat, p, B, .85)
            if lleno(p):
                if p % 2: pon(bat, p, C, .5)
                for k in (.25, .5, .75): pon(bat, p+k, H1, .1)
                if p % 4 == 0:
                    for j, n in enumerate(((76, 81), (77, 72), (79, 76), (74, 79))[(p//4) % 4]): x = t(seg*1.9); f = MIDI(n)*(1+.004*np.sin(2*np.pi*5.5*x)); pon(mel, p+j*2, filtro(np.sign(np.sin(2*np.pi*np.cumsum(f)/SR)), 2600, 'lowpass')*env(x, .02, 1.6), .085)
    elif genero == 'urbano':                             # compás latino (3-3-2), bajo profundo y punteo
        B, C, H1, S = bombo(.32, 50, 6, 9), caja(.17, 26, 240), plato(.05, 80), plato(.09, 34, 5200)
        ac = [(33, (69, 72, 76)), (29, (69, 72, 77)), (36, (67, 72, 76)), (31, (67, 71, 74))]
        punteo = (76, None, 72, 74, None, 76, None, 72)
        for p in range(T-1):
            if callado(p): continue
            b, ns = ac[(p//2) % 4]; par = p % 2
            pon(bat, p, B, .95)
            if lleno(p) or p >= 2:
                for k in ((.75,) if par == 0 else (.5,)): pon(bat, p+k, C, .46)
            for k in (0, .5): pon(bat, p+k, S if k else H1, .10)
            if lleno(p): pon(bat, p+.25, H1, .06); pon(bat, p+.75, H1, .08)
            for k, d in ((0, .7), (.75, .4)) if par == 0 else ((.5, .45),): x = t(seg*d+.08); pon(arm, p+k, np.tanh(1.8*np.sin(2*np.pi*MIDI(b+12)*x))*env(x, .006, 2.4), .40)
            for j in range(4):
                n = punteo[(par*4+j) % 8]
                if n and (lleno(p) or j % 2 == 0): pon(mel, p+j*.25, campana(MIDI(n+(0 if (p//2) % 2 == 0 else -2)), .5, 8), .15)
            if par == 0:
                for n in ns: pon(arm, p, sierra(MIDI(n-12), seg*2, 1100, .8, .05, (1, 1.006)), .06)
    elif genero == 'noticiero':                          # cortina de informativo: cuerdas en semicorcheas, timbal y metales
        B, H1 = bombo(.6, 58, 4, 5), plato(.04, 90, 8500); C = caja(.12, 34, 260, 8000)
        ac = [(38, (62, 65, 69)), (34, (62, 65, 70)), (41, (60, 65, 69)), (36, (60, 64, 67))]                   # re m, Si b, Fa, Do
        for p in range(T-1):
            if callado(p): continue
            b, ns = ac[(p//4) % 4]; q = p % 4
            for j in range(4): pon(arm, p+j*.25, sierra(MIDI((ns+(ns[1],))[j]+(12 if lleno(p) and j == 0 else 0)), seg*.26, 2600, 11, .006, (1, 1.004, .996)), .17 if j == 0 else .11)
            pon(bat, p, H1, .13); pon(bat, p+.5, H1, .09)
            if q in (0, 2) or lleno(p) and q == 3: pon(bat, p+(.5 if q == 3 else 0), B, .8)
            if lleno(p):
                for k, v in ((0, .13), (.25, .08), (.5, .16), (.75, .1)): pon(bat, p+k, C, v)
            pon(arm, p, sierra(MIDI(b), seg*.9, 520, 2.5), .32)
            if q == 0:
                for k, d in ((0, .4), (.75, .22), (1, 1.6)):
                    for n in ns: pon(mel, p+k, sierra(MIDI(n), seg*d+.1, 2800, 3, .02, (1, 1.004)), .085 if lleno(p) else .05)
        for p in range(0, T-1, 1):
            if not callado(p): pon(fx, p, campana(1760, .06, 60), .05)       # teletipo
    if caida < pulsos and genero != 'lofi':              # redoble corto antes de la caída
        ini = max(0, caida-5); x = t((caida-1-ini)*seg); u = x/x[-1]; pon(fx, ini, filtro(rng.normal(size=len(x)), 1200, 'highpass')*u**2.4, .12)
        R1 = caja(.1, 34)
        for p in np.concatenate([np.arange(caida-3, caida-2, .5), np.arange(caida-2, caida-1, .25)]): pon(bat, p, R1, .16+.12*(p-(caida-3))/2)
    if caida < pulsos: pon(fx, caida-1, tic, .5); pon(fx, caida-.5, tic, .5); pon(fx, caida, impacto, .3 if genero == 'lofi' else .5)
    for p in cortes: pon(fx, p-.16/seg, barrido, .14 if genero == 'lofi' else .28)
    for p in golpes: pon(fx, p, impacto, .35 if genero == 'lofi' else .65)
    for p in avisos:
        if genero == 'synthwave': pon(fx, p, np.concatenate([np.sign(np.sin(2*np.pi*988*t(.07))), np.sign(np.sin(2*np.pi*1319*t(.22)))*np.exp(-t(.22)*11)]), .10)
        else: x = t(.13); pon(fx, p, np.sin(2*np.pi*(520*x+1900*x*x))*np.exp(-x*26)*np.minimum(1, x/.004), .34)
    if genero == 'lofi':                                 # cierre con acorde
        for n in (48, 64, 67, 71, 74): pon(arm, T-1, piano(MIDI(n), seg*1.5, 1.6), .18)
    else: pon(fx, T-1, impacto, .5)
    def eco(x, d, g): y = x.copy(); r = int(d*SR); y[r:] += g*x[:-r]; y[2*r:] += g*g*x[:-2*r]; return y
    mel = eco(mel, seg*.75, {'synthwave': .4, 'urbano': .33, 'lofi': .28}.get(genero, .15))
    agacha = np.ones(N)
    if genero in ('synthwave', 'urbano'):
        for p in range(T): i = int(p*seg*SR); d = np.linspace(.45, 1, int(.17*SR))[:max(0, N-i)]; agacha[i:i+len(d)] = d
    m = bat+(arm+mel)*agacha+fx
    if genero == 'lofi': m = filtro(m, 6800, 'lowpass')
    m = np.tanh(1.2*filtro(m, 30, 'highpass')); an = np.zeros(N); r = int(.011*SR); an[r:] = filtro(mel+.6*arm, 500, 'highpass')[:-r]*.4
    guardar(salida, np.stack([m+an, m-an], 1))

def electro(salida, pulsos, seg, caida=None, cortes=(), golpes=(), reserva=()):
    """pulsos: largo total; seg: segundos por pulso; caida: pulso donde explota; cortes/golpes: pulsos con barrido o impacto;
    reserva: pulsos donde la aguja toca el vacío (caída de tono antes, golpe seco y alarma después)."""
    rng = np.random.default_rng(7); N = int(pulsos*seg*SR); bat, mel, fx = (np.zeros(N) for _ in range(3))
    t = lambda d: np.arange(int(d*SR))/SR
    filtro = lambda x, f, tipo: sosfilt(butter(2, f, tipo, fs=SR, output='sos'), x)
    def pon(L, p, s, v=1.0):
        i = int(p*seg*SR)
        if i < 0: s = s[-i:]; i = 0
        s = s[:max(0, N-i)]; L[i:i+len(s)] += v*s
    x = t(.34); bombo = np.sin(2*np.pi*(46*x+7.5*(1-np.exp(-x*32))))*np.exp(-x*9)+.25*np.exp(-x*220)
    x = t(.22); palma = filtro(rng.normal(size=len(x)), [900, 5200], 'bandpass')*(np.exp(-x*24)+.5*np.exp(-((x-.018)*160)**2))
    x = t(.06); hat = filtro(rng.normal(size=len(x)), 7500, 'highpass')*np.exp(-x*70)
    x = t(.2); abierto = filtro(rng.normal(size=len(x)), 7000, 'highpass')*np.exp(-x*17)
    x = t(1.5); impacto = np.sin(2*np.pi*(34*x+9*(1-np.exp(-x*9))))*np.exp(-x*2.6)+.35*filtro(rng.normal(size=len(x)), 1800, 'lowpass')*np.exp(-x*5)
    x = t(.34); barrido = filtro(rng.normal(size=len(x)), [700, 6500], 'bandpass')*np.sin(np.pi*x/.34)**2.5
    x = t(.02); tic = np.sin(2*np.pi*2400*x)*np.exp(-x*260)
    caida = pulsos if caida is None else caida
    notas = [55, 55, 65.41, 49]                         # la menor, compás por compás
    for p in range(int(pulsos)):
        previo, silencio = p < caida, p == caida-1
        if silencio: pon(fx, p, tic, .8); pon(fx, p+.5, tic, .8); continue
        if p == pulsos-1: continue
        pon(bat, p, bombo, .75 if previo else 1)
        if p % 2: pon(bat, p, palma, .22 if previo else .38)
        for k in (.5,) if previo else (.25, .5, .75): pon(bat, p+k, abierto if k == .5 else hat, .11 if previo else .15)
        f = notas[(p//4) % 4]
        for k in (.5,) if previo else (.25, .5, .75):
            x = t(seg*.24); s = sum(np.sin(2*np.pi*f*h*x)/h for h in range(1, 9)); pon(mel, p+k, filtro(s, 420 if previo else 1100, 'lowpass')*np.exp(-x*6), .34)
        if not previo:
            for k, g in ((0, 8), (.75, 9.6), (1.5, 12)) if p % 2 == 0 else ():
                x = t(seg*.5); s = sum(np.sign(np.sin(2*np.pi*f*g*d*x)) for d in (1, 1.006, .994)); pon(mel, p+k, filtro(s, 3000, 'lowpass')*np.exp(-x*9), .055)
    if caida < pulsos:                                  # redoble y subida antes de la caída
        ini = max(0, caida-9); x = t((caida-1-ini)*seg); u = x/x[-1]
        pon(fx, ini, filtro(rng.normal(size=len(x)), 1500, 'highpass')*u**2.2, .16)
        pon(fx, ini, np.sin(2*np.pi*np.cumsum(180*2**(u*2.6))/SR)*u**2, .10)
        for p in np.concatenate([np.arange(caida-5, caida-3, .5), np.arange(caida-3, caida-2, .25), np.arange(caida-2, caida-1, .125)]): pon(bat, p, palma, .10+.20*(p-(caida-5))/4)
        for p in np.arange(ini, caida-1, .25): pon(fx, p, tic, .13)
    for p in cortes: pon(fx, p-.17/seg, barrido, .42)
    for p in golpes: pon(fx, p, impacto, .9)
    for p in reserva:
        x = t(p*seg); u = x/x[-1]; pon(fx, 0, np.sin(2*np.pi*np.cumsum(900*2**(-u**1.6*3))/SR)*(.35+.65*u), .16)
        pon(fx, p, impacto[:int(.3*SR)], .7)
        for k in (0, .5, 1): x = t(.2); pon(fx, p+k, (np.sin(2*np.pi*1318*x)+.5*np.sin(2*np.pi*1976*x))*np.exp(-x*13), .26)
    pon(fx, pulsos-1, impacto, .55)
    bajada = np.ones(N)                                 # la melodía se agacha con cada bombo
    for p in range(int(pulsos)): i = int(p*seg*SR); d = np.linspace(.25, 1, int(.2*SR))[:max(0, N-i)]; bajada[i:i+len(d)] = d
    m = np.tanh(1.25*(bat+mel*bajada+fx)); ec = np.zeros(N); r = int(.012*SR); ec[r:] = filtro(m, 900, 'highpass')[:-r]*.22
    guardar(salida, np.stack([m+ec, m-ec], 1))

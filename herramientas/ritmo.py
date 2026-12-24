"""Pista original con ritmo, armada a medida de cada Reel (sin derechos de terceros).
Los golpes, barridos y la subida caen en los mismos pulsos que los cortes del video."""
import wave
import numpy as np
from scipy.signal import butter, sosfilt
SR = 48000

def pista(salida, pulsos, seg, caida=None, cortes=(), golpes=(), reserva=()):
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
    st = np.stack([m+ec, m-ec], 1); st *= .89/np.abs(st).max(); f = int(.12*SR); st[-f:] *= np.linspace(1, 0, f)[:, None]
    with wave.open(str(salida), 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st*32767).astype('<i2').tobytes())

"""Música propia para la línea editorial: piano, cuerdas, jazz, deep y minimal. Instrumentos suaves y sala con reverberación.
La usa ritmo.py. 'caida' es el pulso donde entra el resto de los instrumentos (sin redobles ni explosiones)."""
import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt
SR = 48000
PULSOS = {'piano': 24, 'cuerdas': 17, 'jazz': 21, 'deep': 15, 'minimal': 18}     # cuadros de video por pulso
HZ = lambda n: 440*2**((n-69)/12)
# otra progresión por género: las variantes 1 y 3 la usan; 2 y 3 además cambian de tonalidad
OTRA = {'piano': [(31, (55, 59, 62, 66)), (33, (52, 57, 59, 64)), (30, (54, 57, 61, 64)), (35, (54, 61, 62, 66))], 'cuerdas': [(43, (62, 67, 70)), (38, (62, 65, 69)), (34, (62, 65, 70)), (45, (61, 64, 69))],
        'jazz': [(43, (58, 62, 65, 69)), (36, (58, 62, 64, 69)), (41, (57, 60, 64, 67)), (38, (60, 63, 66, 70))], 'deep': [(38, (60, 65, 69, 72)), (33, (60, 64, 67, 71)), (29, (60, 64, 67, 72)), (31, (59, 62, 65, 69))],
        'minimal': [(34, (65, 70, 74, 77)), (41, (65, 69, 72, 76)), (38, (65, 69, 74, 77)), (36, (64, 67, 72, 74))]}

def componer(pulsos, seg, caida, golpes, genero, variante=0):
    otra = variante % 2; tono = (0, 0, 3, -2)[variante]; HZ = lambda n: 440*2**((n+tono-69)/12)
    rng = np.random.default_rng(sum(map(ord, genero))+variante); N = int(pulsos*seg*SR); T = int(pulsos); caida = pulsos if caida is None else caida
    seco, sala = np.zeros((N, 2)), np.zeros((N, 2)); t = lambda d: np.arange(int(d*SR))/SR
    def filtro(x, f, tipo, n=2): return sosfilt(butter(n, f, tipo, fs=SR, output='sos'), x)
    def pon(p, s, v=1., pan=0., rev=.3):                 # pan -1 izquierda, 1 derecha; rev = cuánto va a la sala
        i = max(0, int(p*seg*SR)); s = s[:max(0, N-i)]; lr = np.array([np.sqrt((1-pan)/2), np.sqrt((1+pan)/2)])*v*1.414
        seco[i:i+len(s)] += s[:, None]*lr; sala[i:i+len(s)] += s[:, None]*lr*rev
    def rampa(x, a, s): return np.minimum(1, x/a)*np.minimum(1, (x[-1]-x)/s)
    def piano(n, d, fuerza=.6):                          # piano con sordina: parciales apenas desafinados y macillo blando
        f = HZ(n); x = t(d); s = np.zeros(len(x))
        for h in range(1, 11):
            g = f*h*np.sqrt(1+.00035*h*h)
            if g > 9000: break
            s += np.sin(2*np.pi*g*x+h)*h**(-1.9+.7*fuerza)*(.7*np.exp(-x*(1.1+.55*h)*(f/260)**.4)+.3*np.exp(-x*(.5+.16*h)))
        m = filtro(rng.normal(size=int(.03*SR)), 900, 'lowpass')*np.exp(-t(.03)*160); s[:len(m)] += m*.35; return s*np.minimum(1, x/.004)*np.minimum(1, (x[-1]-x)/.08)
    def arco(n, d, a=.35, s=.5, brillo=1500):            # sección de cuerdas: varios intérpretes con vibrato propio
        x = t(d); y = np.zeros(len(x))
        for k in range(5): v = 1+.0022*np.sin(2*np.pi*(5+.25*k)*x+k*1.7)+(k-2)*.0016; y += 2*((np.cumsum(HZ(n)*v)/SR+k*.21) % 1)-1
        return filtro(y/5, brillo, 'lowpass')*rampa(x, a, s)
    def rhodes(n, d, c=1.6): x = t(d); f = HZ(n); return np.sin(2*np.pi*f*x+.9*np.exp(-x*5)*np.sin(2*np.pi*f*x)+.12*np.exp(-x*20)*np.sin(2*np.pi*f*13*x))*np.exp(-x*c)*rampa(x, .006, .05)*(1+.14*np.sin(2*np.pi*4.6*x))
    def marimba(n, d=.9): x = t(d); f = HZ(n); return (np.sin(2*np.pi*f*x)*np.exp(-x*6)+.32*np.sin(2*np.pi*f*3.93*x)*np.exp(-x*22)+.08*np.sin(2*np.pi*f*9.2*x)*np.exp(-x*60))*np.minimum(1, x/.002)
    def contrabajo(n, d): x = t(d); f = HZ(n); s = sum(np.sin(2*np.pi*f*h*x)*h**-1.5*np.exp(-x*(1.2+.9*h)) for h in range(1, 8)); s[:int(.012*SR)] += filtro(rng.normal(size=int(.012*SR)), 1800, 'lowpass')*.25; return s*rampa(x, .006, .06)
    def bombo(f0=46, c=9, cl=.05): x = t(.45); return np.sin(2*np.pi*(f0*x+3.4*(1-np.exp(-x*36))))*np.exp(-x*c)*np.minimum(1, x/.002)+cl*np.exp(-x*260)
    def ruido(d, banda, c, a=.002): x = t(d); return filtro(rng.normal(size=len(x)), banda, 'bandpass')*np.exp(-x*c)*np.minimum(1, x/a)
    lleno = lambda p: p >= caida
    fin = T-2                                            # los dos últimos pulsos quedan para que respire el final

    if genero == 'piano':
        ac = [(35, (54, 61, 62, 66)), (31, (55, 59, 62, 66)), (38, (54, 57, 62, 64)), (33, (52, 57, 59, 64))]    # si m9, Sol7M, Re9, La sus
        if otra: ac = OTRA[genero]
        mel = [74, None, 78, 76, None, 73, 69, None, 73, 69, None, 66, 74, None, 73, 71] if otra else [78, None, 76, 74, 73, None, 74, 69, 66, None, 69, 74, 71, None, 73, 76]
        for p in range(fin):
            b, ns = ac[(p//2) % 4]
            if p % 2 == 0:
                pon(p, piano(b, seg*3.2, .3), .5, -.2, .35); pon(p, piano(b+12, seg*3, .2), .22, -.1, .35)
                if lleno(p): [pon(p, arco(n, seg*2.4, .5, .7, 1100), .07, (-.5, .5, -.2, .3)[j], .8) for j, n in enumerate(ns)]
            for j in range(2): pon(p+j/2+rng.normal(0, .006), piano(ns[(p*2+j) % 4], seg*1.9, .2+.1*(j == 0)), .26, .15, .4)
            m = mel[p % 16]
            if m and (lleno(p) or p % 2 == 0): pon(p+rng.normal(0, .005), piano(m, seg*2.6, .5), .34, .25, .55); lleno(p) and pon(p, piano(m-12, seg*2, .2), .12, .1, .4)
            if lleno(p) and p % 2 == 0: pon(p, bombo(40, 8, 0), .38, 0, .1)
        for j, n in enumerate((38, 50, 57, 62, 66, 73)): pon(fin+j*.06, piano(n, seg*2, .35), .3, (j-2.5)*.15, .6)
    elif genero == 'cuerdas':
        ac = [(38, (62, 65, 69)), (34, (62, 65, 70)), (43, (62, 67, 70)), (45, (61, 64, 69))]                     # re m, Si b, sol m, La
        if otra: ac = OTRA[genero]
        for p in range(fin):
            b, ns = ac[(p//4) % 4]; u = min(1, p/max(1, caida))
            if p % 4 == 0: [pon(p, arco(n, seg*4.4, .25, .4, 900+700*u), .11 if lleno(p) else .05+.05*u, (-.6, .6, .1)[j], .7) for j, n in enumerate(ns)]; pon(p, arco(b, seg*4.3, .12, .4, 520), .26, 0, .3)
            for j in range(4): n = (ns[0], ns[2], ns[1], ns[2])[j]; pon(p+j/4, arco(n, seg*.3, .018, .05, 1500+900*u), (.20 if j == 0 else .13)*(.55+.45*u if not lleno(p) else 1), (-.35, .35)[j % 2], .45); lleno(p) and pon(p+j/4, arco(n+12, seg*.3, .018, .05, 3000), .07, (.4, -.4)[j % 2], .5)
            if lleno(p) and p % 2 == 0 or not lleno(p) and p % 4 == 0: pon(p, bombo(38, 5, .02), .75 if lleno(p) else .4, 0, .35)
            if lleno(p) and p % 4 == 3: pon(p+.5, bombo(52, 8, .02), .4, .2, .35)
            if lleno(p) and p % 4 == 0: m = ((79, 77, 74, 76) if otra else (74, 77, 79, 76))[(p//4) % 4]; pon(p, arco(m, seg*3.9, .2, .5, 2400), .12, .2, .8); pon(p, piano(m, seg*3, .7), .16, .2, .7)
        for j, n in enumerate((26, 38, 50, 57, 62, 65)): pon(fin, arco(n, seg*2, .05, seg*1.3, 1100), .13, (j-2.5)*.2, .7)
        pon(fin, bombo(36, 4, .02), .8, 0, .5)
    elif genero == 'jazz':
        ac = [(38, (60, 64, 65, 69)), (43, (59, 64, 65, 69)), (36, (59, 62, 64, 67)), (45, (61, 65, 67, 70))]      # re m9, Sol13, Do9, La alterado
        if otra: ac = OTRA[genero]
        ba = [[38, 41, 45, 44], [43, 47, 50, 46], [36, 40, 43, 46], [45, 49, 43, 39]]; frase = {1: (76, .64), 2: (74, 0), 6: (72, .64), 7: (71, 0), 9: (79, 0), 10: (76, .64), 13: (73, .64), 14: (70, 0)}; sw = .64
        if otra: ba = [[43, 46, 50, 48], [48, 46, 43, 40], [41, 45, 48, 45], [38, 42, 45, 44]]; frase = {1: (74, .64), 2: (77, 0), 5: (76, .64), 7: (72, 0), 9: (69, 0), 10: (72, .64), 13: (72, .64), 15: (70, 0)}
        for p in range(fin):
            b, ns = ac[(p//4) % 4]; q = p % 4; pon(p+rng.normal(0, .008), contrabajo(ba[(p//4) % 4][q]-(0 if lleno(p) or q == 0 else 0), seg*1.05), .62 if q in (0, 2) or lleno(p) else 0, -.05, .12)
            if q == 0 or q == 2 and lleno(p): [pon(p+(sw if q == 2 else 0)+j*.012, rhodes(n, seg*(2.2 if q == 0 else 1), 1.4), .13, (-.4, .4, -.2, .2)[j], .45) for j, n in enumerate(ns)]
            x = t(seg*.95); pon(p, filtro(rng.normal(size=len(x)), [1400, 7000], 'bandpass')*np.sin(np.pi*x/x[-1])**1.5, .05, .25, .2)       # escobillas
            if q % 2: pon(p, ruido(.16, [900, 6000], 26), .17, .15, .3)
            if lleno(p): pon(p, ruido(.5, [6500, 14000], 9), .055, .4, .25); q % 2 and pon(p+sw, ruido(.3, [6500, 14000], 14), .035, .4, .25); q == 0 and pon(p, bombo(48, 11, .02), .3, 0, .1)
            if p % 16 in frase and (lleno(p) or p < 4): m, k = frase[p % 16]; pon(p+k, rhodes(m, seg*2, 1.8), .17, .15, .6)
        for j, n in enumerate((38, 57, 60, 64, 65, 72)): pon(fin+j*.03, rhodes(n, seg*2, 1.2), .15, (j-2.5)*.15, .6)
        pon(fin, contrabajo(38, seg*2), .6)
    elif genero == 'deep':
        ac = [(33, (60, 64, 67, 71)), (29, (60, 64, 67, 72)), (38, (60, 65, 69, 72)), (40, (59, 62, 67, 71))]      # la m9, Fa7M9, re m7, mi m7
        if otra: ac = OTRA[genero]
        for p in range(fin):
            b, ns = ac[(p//4) % 4]; q = p % 4
            if p % 4 == 0: [pon(p, arco(n, seg*4.3, .3, .5, 700), .045, (-.7, .7, -.3, .3)[j], .8) for j, n in enumerate(ns)]
            for k in {0: (0,), 1: (.5,), 2: (), 3: (.25,)}[q]: [pon(p+k, rhodes(n, seg*1.1, 4.2), .135, (-.35, .35, -.15, .15)[j], .6) for j, n in enumerate(ns)]
            if lleno(p) or p >= caida/2: pon(p, bombo(47, 9, .05), .72 if lleno(p) else .45, 0, .04)
            if lleno(p):
                for k, n, d in {0: ((.5, 0, .4),), 1: ((.75, 0, .2),), 2: ((.5, 7, .4),), 3: ((.5, 12, .3),)}[q]: x = t(seg*d+.1); pon(p+k, np.sin(2*np.pi*HZ(b+n)*x)*rampa(x, .008, .05)*np.exp(-x*1.6), .5, 0, .05)
                q % 2 and pon(p, ruido(.14, [1200, 7000], 30), .12, 0, .4); pon(p+.5, ruido(.12, [7000, 14000], 30), .10, .1, .15)
            for k in (.25, .75): pon(p+k, ruido(.05, [6000, 12000], 70, .008), .05 if lleno(p) else .03, -.4, .2)
        [pon(fin, rhodes(n, seg*2, 1.4), .15, (j-2)*.2, .7) for j, n in enumerate((45, 60, 64, 67, 71))]; pon(fin, bombo(42, 6, .02), .6, 0, .2)
    else:                                                # minimal: marimba que se superpone, colchón y chasquido
        ac = [(41, (65, 69, 72, 76)), (36, (64, 67, 72, 74)), (38, (65, 69, 74, 77)), (34, (65, 70, 74, 77))] if not otra else OTRA[genero]; pat = (0, 2, 1, 3, 2, 0, 3, 1)
        for p in range(fin):
            b, ns = ac[(p//4) % 4]; q = p % 4
            if q == 0: [pon(p, arco(n-12, seg*4.4, .4, .6, 900), .05, (-.6, .6, -.2, .2)[j], .8) for j, n in enumerate(ns)]
            for j in range(4):
                if lleno(p) or j != 1: pon(p+j/4, marimba(ns[pat[(p*4+j) % 8]]+(12 if lleno(p) and j == 3 and q % 2 else 0)), .30 if j == 0 else .19, (-.4, .1, .4, -.1)[j], .4)
            if lleno(p):
                if q % 2: pon(p, ruido(.09, [1500, 5200], 48), .30, .1, .5)
                if q in (0, 2): pon(p, bombo(48, 9, .02), .55, 0, .05)
                x = t(seg*.8); q in (0, 2) and pon(p, np.sin(2*np.pi*HZ(b)*x)*rampa(x, .01, .08)*np.exp(-x*1.8), .42, 0, .05); pon(p+.5, ruido(.06, [7000, 14000], 60), .05, .3, .2)
            elif q == 0: pon(p, piano(b, seg*3, .3), .4, 0, .4)
        for j, n in enumerate((41, 53, 65, 69, 72, 76)): pon(fin+j*.05, marimba(n, 1.2) if j > 1 else piano(n, seg*2, .3), .28, (j-2.5)*.15, .7)
    if 0 < caida < pulsos: x = t(1.6); pon(caida, np.sin(2*np.pi*(34*x+3*(1-np.exp(-x*9))))*np.exp(-x*2.6), .30, 0, .3)       # apoyo grave, sin estallido
    for p in golpes: x = t(1.4); pon(p, np.sin(2*np.pi*(32*x+3*(1-np.exp(-x*9))))*np.exp(-x*3), .30, 0, .3)
    x = t(2.4); ir = np.stack([filtro(rng.normal(size=len(x)), [220, 5200], 'bandpass')*np.exp(-x*2.7)*np.minimum(1, x/.012) for _ in range(2)], 1); ir /= np.sqrt((ir**2).sum(0))
    m = seco+np.stack([fftconvolve(sala[:, c], ir[:, c])[:N] for c in (0, 1)], 1)*.9
    m = np.stack([filtro(filtro(m[:, c], 34, 'highpass')-.35*filtro(m[:, c], 95, 'lowpass', 1)+1.1*filtro(m[:, c], 1100, 'highpass', 1), 13000, 'lowpass') for c in (0, 1)], 1); m /= np.abs(m).max(); m = np.tanh(1.5*m)
    f = int(.7*SR); m[-f:] *= np.cos(np.linspace(0, np.pi/2, f))[:, None]; return m

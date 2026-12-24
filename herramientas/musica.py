"""Uso: python herramientas/musica.py
Base ambiental original y provisoria (sin derechos de terceros)."""
import math, wave, array, random
from pathlib import Path
SR, BPM = 44100, 96; b = 60/BPM; N = int(SR*b*32); L = array.array('d', bytes(8*N)); random.seed(4)
for c, ac in enumerate([(110,164.81,220,261.63),(87.31,174.61,220,261.63),(130.81,196,261.63,329.63),(98,146.83,196,246.94)]*2):
    ini = int(c*4*b*SR); n = int(4*b*SR)
    for f in ac:
        for i in range(n): 
            e = min(1, i/(SR*.5), (n-i)/(SR*.4)); s = i/SR
            L[(ini+i) % N] += .05*e*(math.sin(6.2832*f*s)+.4*math.sin(6.2832*f*2.003*s))
for k in range(32):
    ini = int(k*b*SR)
    for i in range(int(.28*SR)):
        s = i/SR; L[(ini+i) % N] += .42*math.exp(-s*14)*math.sin(6.2832*(48*s+4*(1-math.exp(-s*30))))
    j = ini+int(b/2*SR)
    for i in range(int(.05*SR)): L[(j+i) % N] += .05*math.exp(-i/SR*90)*random.uniform(-1, 1)
m = max(map(abs, L)); o = Path(__file__).resolve().parent.parent/'2-banco/musica/base-propia.wav'
with wave.open(str(o), 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(array.array('h', [int(x/m*26000) for x in L]).tobytes())

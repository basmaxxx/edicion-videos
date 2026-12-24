# Edición de videos

Arma Reels verticales (1080x1920) a partir de una receta: clips, textos animados, contadores, voz y música.

## Empezar

Necesita Windows y Python 3.

```powershell
pip install -r requirements.txt
python herramientas/preparar.py
python herramientas/editar.py 3-proyectos/reel-01-mil-kilometros.json
```

`preparar.py` baja FFmpeg y los clips de Pexels, y genera la música base. La receta de ejemplo también usa `1-entrada/marca/zs-ficha.jpg`, una foto de marca que no está en el repositorio: hay que ponerla a mano.

El video, la portada y el texto quedan en `4-para-aprobar`.

## Flujo

| Carpeta | Uso |
|---|---|
| `1-entrada` | Videos, voz y material de marca propios |
| `2-banco` | Clips y música, con su origen y licencia en `fuentes.csv` |
| `3-proyectos` | Una receta `.json` por video |
| `4-para-aprobar` | Resultados para revisar |
| `5-publicado` | Lo que ya salió |

Los videos, fotos, audios y programas no se suben al repositorio.

## Receta

General: `escenas`, `musica`, `voz` (o `null`), `vol_musica`, `portada` (segundo del que sale la imagen) y `copy`.

Cada escena:

| Campo | Qué hace |
|---|---|
| `clip`, `dur` | Video o foto, y duración en segundos |
| `desde`, `vel` | Segundo inicial y velocidad del clip |
| `texto`, `tam`, `chico` | Título, su tamaño y texto secundario |
| `numero`, `hasta`, `dec` | Contador: `#` se reemplaza por el número; `dec` son los decimales |
| `boton`, `legal`, `legal_oscuro` | Botón, aviso legal y aviso en color oscuro |
| `y`, `oscurecer`, `foco` | Altura del texto, sombra detrás y encuadre horizontal de las fotos |
| `cruce` | Transición de entrada (`fade`, `smoothup` y otras de `xfade`) |

Para pasar una foto horizontal a vertical:

```powershell
python herramientas/placa_vertical.py foto.jpg salida.jpg 0.17 0.82 610
```

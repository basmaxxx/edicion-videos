# Edición de videos

Arma Reels verticales (1080x1920) a partir de una receta: clips, textos animados, contadores, voz y música.

## Empezar

Necesita Windows y Python 3.

```powershell
pip install -r requirements.txt
python herramientas/preparar.py
python herramientas/editar.py 3-proyectos/reel-01-mil-kilometros.json
```

`preparar.py` baja FFmpeg y los clips de Pexels, y genera la música base. La receta de ejemplo también usa `1-entrada/marca/logo-mg.png`, un logo de marca que no está en el repositorio: hay que ponerlo a mano.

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
| `animacion` | En lugar de `clip`: esquema de un auto híbrido (`intento`, `enchufe`, `partes`, `electrico`, `ambos`, `carga`, `freno`, `bateria`, `quieto`) |
| `guion` | Frase para grabar; se exporta a `-guion.txt` con el segundo en que entra |
| `desde`, `vel` | Segundo inicial y velocidad del clip |
| `texto`, `tam`, `chico` | Título, su tamaño y texto secundario |
| `numero`, `hasta`, `dec` | Contador: `#` se reemplaza por el número; `dec` son los decimales |
| `boton`, `legal`, `legal_oscuro` | Botón, aviso legal y aviso en color oscuro |
| `y`, `oscurecer`, `foco` | Altura del texto, sombra detrás y encuadre horizontal de las fotos |
| `cruce` | Transición de entrada (`fade`, `smoothup` y otras de `xfade`) |

### Estilo dinámico

Con `"estilo": "dinamico"` los cortes, golpes y textos caen en el pulso de una pista propia, armada para ese video. `caida` es el pulso donde explota la música. Un pulso son 14 cuadros (0,47 s).

| Campo | Qué hace |
|---|---|
| `pulsos` | Duración de la escena, en lugar de `dur` |
| `clip`, `animacion` o `fondo` | Imagen de base; fondos dibujados: `ruta`, `rojo`, `oscuro`, `tanque`, `segundos`, `barras`, `podio`, `enchufe`, `londres`, `antiguo`, `espana`, `china`, `banderas` (los que reaccionan lo hacen a los `cae` segundos) |
| `sacude` | Pulso en que la cámara tiembla dentro de la escena |
| `corte` | Cómo entra: `zoom`, `golpe` (destello y sacudida), `latigo`, `latigo_v` |
| `giro`, `acelera`, `luz` | Giro en grados, zoom creciente y brillo del clip |
| `texto` | `|` separa renglones, `*así*` va en una caja y `_` une palabras que entran juntas |
| `tam`, `entra`, `paso` | Tamaño (uno o por renglón), pulso de entrada y pulsos entre palabras |
| `contador` | `{"a": 1000, "unidad": "KM"}`; sigue de una escena a la otra |
| `logo`, `logo_y`, `logo_tam` | Logo de `1-entrada/marca/logo-mg.png` |
| `chico`, `boton`, `legal` | Igual que en el estilo común; con `_entra` y `_y` se ajustan |

### Varias versiones de un mismo video

Con `"versiones": {"corta": {}, "larga": {}}` se genera un video por versión. Cada escena puede llevar los cambios de una versión bajo su nombre, por ejemplo `"corta": {"dur": 3}`, o `"corta": false` para sacarla. Cada versión también puede cambiar datos generales, como `voz` o `copy`. 

Para pasar una foto horizontal a vertical:

```powershell
python herramientas/placa_vertical.py foto.jpg salida.jpg 0.17 0.82 610
```

## Flujo completo

1. **Producción.** Los lunes se preparan tres videos siguiendo `PRODUCCION.md`. `herramientas/revisar.py` controla formato, sonido, datos y licencias.
2. **Aprobación.** `python herramientas/aprobar.py` muestra cada video pendiente y pide la fecha de salida.
3. **Publicación.** `python herramientas/instagram.py publicar` publica lo aprobado cuya hora ya llegó. Si el video o el texto cambiaron después de la aprobación, no sale.
4. **Medición.** `python herramientas/instagram.py medir` guarda los resultados en `plan/resultados.csv`.

`python herramientas/programar.py` deja los pasos 3 y 4 en el Programador de tareas de Windows: revisa si hay algo para publicar cada 15 minutos y mide todos los días a las 9. Lo que pasa queda en `plan/automatico.log`; con `--quitar` se borran las tareas.

Para conectar la cuenta (`python herramientas/instagram.py conectar`) hacen falta un Instagram profesional vinculado a una página de Facebook y una app de Meta. El acceso se guarda cifrado en el usuario de Windows, fuera del repositorio.

`plan/` (temas, aprobaciones y resultados) no se sube.

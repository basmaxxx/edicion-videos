# Reglas de producción

Marca: asesor de MG Pilar, cuenta personal (no oficial). Público: Nordelta y zona norte del GBA. Modelo principal: ZS Hybrid+. Tono premium, cercano y claro, en español rioplatense.

## Cada tanda
1. Leer `plan/automatico.log` si existe y contar los errores de publicación. Leer también `plan/temas.csv`, `plan/resultados.csv` si existe, `datos/` y las recetas anteriores de `3-proyectos`.
2. Elegir 3 temas pendientes. Priorizar los que se parezcan a lo que mejor funcionó (envíos y tiempo de visualización comparados con el promedio de la cuenta). No repetir formato en los tres. Usar temas con `necesita_filmar = si` solo si el material está en `1-entrada/videos`.
3. Escribir una receta por video en `3-proyectos/reel-NN-tema.json` y producirla con `python herramientas/editar.py`.
4. Correr `python herramientas/revisar.py NOMBRE ...`, corregir hasta que no haya errores y **mirar** la hoja de cuadros de `plan/control`.
5. Actualizar `plan/temas.csv` y escribir el resumen en `plan/semanas/AAAA-MM-DD.md`.

## Cada video
- **Estética refinada, siempre** (pedido de la persona, 25/12/2026: el público de Nordelta necesita algo más cuidado). Todos los videos usan `"estilo": "editorial"`. Quedaron rechazados `arcade`, `comic`, `noticiero` y `chat`; `dinamico` queda solo para volver a producir los ya publicados.
  - Imagen real con color corregido o dibujo de línea fina. Un solo elemento protagonista por escena y mucho aire. Rojo solo como acento mínimo.
  - Garamond con mayúsculas de oración; la *cursiva* marca una sola idea por pantalla. Títulos de dos renglones como máximo. Nada de cajas de color, emojis, signos de exclamación, sacudidas, destellos ni textos que rebotan.
  - Tono sobrio: se invita, no se grita. El remate puede tener humor, sin burla.
- **Variar dentro de esa línea.** En una tanda, los tres videos cambian de tratamiento y de música:
  | tratamiento | sirve para | música | modelo |
  |---|---|---|---|
  | lámina: papel y dibujo a lápiz | historia, origen de las cosas | `piano` | reel-09 |
  | noche: lluvia, luces, espejo | anécdotas con intriga | `jazz` | reel-07 |
  | cine: ruta al atardecer y número grande | récords y datos fuertes | `cuerdas` | reel-06 |
  | revista: papel, foto enmarcada, barras finas | noticias y comparaciones | `minimal` | reel-08 |
  | producto: detalles del auto de cerca | ZS, consultas | `deep` | reel-10 |
- A la persona le gustan las **curiosidades** y las **noticias de la marca**: en cada tanda, al menos una curiosidad. Un resumen de noticias cada dos semanas, solo si hay novedades reales.
- **Contexto en curiosidades e historia** (pedido de la persona, 25/12/2026: sin contexto el video "queda descolocado"). Quien no sabe nada de MG tiene que entenderlo solo. Orden: pregunta; dónde y cuándo (`etiqueta`); quién era y qué buscaba; el dato; un detalle que lo haga creíble; qué pasó después o qué queda hoy; cierre. Entre 25 y 35 segundos, con una frase de apoyo (`bajada`, hasta 41 caracteres) en casi todas las escenas y la fuente en el cierre. No mostrar nada que la fuente no diga, tampoco en los dibujos.
- Curiosidades y noticias: buscar en la web, confirmar en la página original (dos fuentes si se puede) y anotar en `datos/` con enlace, fecha y qué no decir. Si no se confirma, no va. Las noticias llevan fecha y dicen que la cuenta no es oficial.
- Ritmo: cambio de imagen o de texto cada 1,5 a 3 segundos, sobre el pulso de la música. Una intriga al principio y la respuesta en la `caida`. Los textos con datos quedan al menos 2 segundos.
- No repetir el mismo fondo dos escenas seguidas, salvo que el dibujo continúe.
- El primer cuadro decide todo: algo reconocible sin leer (un objeto grande, del tema), nítido y ya en movimiento. Nunca abrir con un clip de tránsito con lluvia, oscuro o borroso; la persona rechazó ese arranque.
- Pregunta o dato en el primer cuadro, con movimiento. Una sola idea. Que dure lo que pide la idea, menos de 3 minutos.
- Cierre que invite a enviarlo a alguien. Máximo 5 hashtags. Incluir `guion` para grabar la voz, a no más de 3 palabras por segundo.
- Texto entre y = 250 y y = 1500, lejos del borde derecho.
- Se pueden crear dibujos nuevos en `herramientas/editorial.py` (función nueva en `DIBUJOS`), de línea fina y genéricos. No imitar el diseño de un auto ni logos.

## Carruseles
- Referencia que eligió la persona (26/12/2026): una imagen grande y limpia, mucho espacio, mayúsculas espaciadas, listas de datos en letra de máquina con un solo punto rojo, y el auto o el dibujo que sigue de una lámina a la otra. Sin precios, aunque alguna referencia los tuviera.
- Entre 4 y 6 láminas de 1080x1350. La primera plantea la idea, el medio la explica y la última invita a guardar, mandar o escribir por WhatsApp. Las comparaciones van enteras en una sola lámina, para que se puedan guardar.
- Se arman con `python herramientas/carrusel.py 3-proyectos/carrusel-XX.json` y se miran todas las láminas en grande antes de mostrarlas. Se aprueban con `aprobar.py`, igual que los videos.
- En Instagram: subir las láminas juntas y en orden (1, 2, 3…), elegir recorte 4:5 (por defecto las corta cuadradas), texto de `texto.txt` y lugar Nordelta. Mirar que el orden y el recorte estén bien en la vista previa.
- El concesionario autorizó publicar las fotos de la ficha del ZS (26/12/2026, según el vendedor).
- Las imágenes que mandó la persona como referencia no se publican ni se recortan: son piezas de otros. El techo panorámico y la cámara 360 son solo de la Luxury.

## Publicar
- Se publica desde Chrome, sin la API de Meta. Solo un video concreto que la persona aprobó en esa conversación. También uno que la persona haya aprobado antes, si una tarea programada para ese video lo publica en la fecha registrada en `plan/publicaciones.json`.
- Antes: mirar `plan/publicaciones.json` para no repetir y correr `python herramientas/revisar.py NOMBRE`. Si el video pasa los 10 MB, subir una copia más liviana.
- En Instagram: formato 9:16, portada `.jpg`, texto del `.txt` y lugar Nordelta. Revisar la vista previa antes de compartir.
- Después: abrir la publicación, comprobarla y correr `python herramientas/aprobar.py --publicado NOMBRE ENLACE`.
- Uno por vez: Reels los domingos, martes y jueves, y carruseles los sábados, a las 20 h (punto de partida: estudio de Buffer, enero de 2026). Cambiarlo cuando haya resultados propios.
- Instagram web no ofrece programar en esta cuenta. El calendario vive en `plan/publicaciones.json`: se registra con `aprobar.py NOMBRE "FECHA"` y una sola tarea programada publica Reels los domingos, martes y jueves, y carruseles los sábados, según lo que diga `aprobar.py --toca`. `--calendario` lista lo que viene, `--mover` cambia una fecha y `--quitar` lo baja.
- Enero de 2027 está completo. La tanda de los lunes prepara videos para febrero: sugerir el primer domingo, martes o jueves a las 20 h que esté libre después del último de `--calendario`, contando también las fechas ya sugeridas en `plan/semanas/`. No salen hasta que la persona los apruebe. Solo una filmación nueva del ZS justifica proponer un cambio en enero.
- Un video aprobado no se vuelve a producir: si cambia el archivo, la publicación se frena sola.

## Nunca
- Publicar datos que no estén en `datos/`, ni precios, cuotas, bonificaciones o stock. Los precios van por WhatsApp.
- Inventar testimonios, resultados o experiencias propias del vendedor.
- Decir que el ZS se diseñó o se fabrica en Europa, o que MG es europea sin aclarar que hoy es del grupo chino SAIC. Ver `datos/mg-europa.json`.
- Atacar a otras marcas, mostrar maniobras peligrosas o prometer autonomía eléctrica, ahorro en pesos o seguridad total.
- Usar material que no figure como `apto` en `2-banco/fuentes.csv`, videos ajenos, fotos de prensa o canciones comerciales.
- Descargar archivos, instalar programas, aprobar, publicar, hacer commit o push sin que la persona lo pida.

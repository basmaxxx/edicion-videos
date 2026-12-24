# Reglas de producción

Marca: asesor de MG Pilar, cuenta personal (no oficial). Público: Nordelta y zona norte del GBA. Modelo principal: ZS Hybrid+. Tono premium, cercano y claro, en español rioplatense.

## Cada tanda
1. Leer `plan/automatico.log` si existe y contar los errores de publicación. Leer también `plan/temas.csv`, `plan/resultados.csv` si existe, `datos/` y las recetas anteriores de `3-proyectos`.
2. Elegir 3 temas pendientes. Priorizar los que se parezcan a lo que mejor funcionó (envíos y tiempo de visualización comparados con el promedio de la cuenta). No repetir formato en los tres. Usar temas con `necesita_filmar = si` solo si el material está en `1-entrada/videos`.
3. Escribir una receta por video en `3-proyectos/reel-NN-tema.json` y producirla con `python herramientas/editar.py`.
4. Correr `python herramientas/revisar.py NOMBRE ...`, corregir hasta que no haya errores y **mirar** la hoja de cuadros de `plan/control`.
5. Actualizar `plan/temas.csv` y escribir el resumen en `plan/semanas/AAAA-MM-DD.md`.

## Cada video
- Usar siempre `"estilo": "dinamico"`: la persona pidió videos más dinámicos el 24/12/2026. Modelo a seguir: `3-proyectos/reel-01-mil-kilometros.json`.
- Cambio de imagen o de texto cada 1 o 2 pulsos (medio a un segundo); ninguna escena pasa de 5 pulsos. Una intriga al principio y la respuesta en la `caida` de la música. Los textos con datos quedan en pantalla al menos 3 pulsos.
- Como mucho un `golpe` (destello) por segundo. Alternar clips, fondos dibujados y animación; no repetir el mismo fondo dos escenas seguidas.
- El primer cuadro decide todo: algo reconocible sin leer (un objeto grande, del tema), con color fuerte y ya en movimiento. Nunca abrir con un clip de banco oscuro o borroso; la persona rechazó ese arranque.
- Pregunta o dato en el primer cuadro, con movimiento. Una sola idea. Que dure lo que pide la idea, menos de 3 minutos.
- Cierre que invite a enviarlo a alguien. Máximo 5 hashtags. Incluir `guion` para grabar la voz, a no más de 3 palabras por segundo.
- Texto entre y = 250 y y = 1500, lejos del borde derecho.
- Se pueden crear animaciones nuevas en `herramientas/animacion.py`, con dibujos genéricos. No imitar el diseño de un auto ni logos.

## Nunca
- Publicar datos que no estén en `datos/`, ni precios, cuotas, bonificaciones o stock. Los precios van por WhatsApp.
- Inventar testimonios, resultados o experiencias propias del vendedor.
- Decir que el ZS se diseñó o se fabrica en Europa, o que MG es europea sin aclarar que hoy es del grupo chino SAIC. Ver `datos/mg-europa.json`.
- Atacar a otras marcas, mostrar maniobras peligrosas o prometer autonomía eléctrica, ahorro en pesos o seguridad total.
- Usar material que no figure como `apto` en `2-banco/fuentes.csv`, videos ajenos, fotos de prensa o canciones comerciales.
- Descargar archivos, instalar programas, aprobar, publicar, hacer commit o push sin que la persona lo pida.

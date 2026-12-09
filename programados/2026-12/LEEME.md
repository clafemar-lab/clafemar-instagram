# Campaña «Fiestas tranquilas» · 9 al 25 de diciembre de 2026

## Automático (Instagram + Facebook)
Sale solo a la hora indicada **cuando tiene `"aprobado": true`** en `calendario.json`. GitHub revisa a las 9:07 a. m., 12:37 p. m., 7:07 p. m. y 9:07 p. m. (hora de RD).

| Fecha | Hora | Pieza |
|---|---|---|
| Jue 10 | 7:07 p. m. | Carrusel · 5 coberturas del seguro de viaje (azul) |
| Jue 10 | 9:07 p. m. | Historia · respuesta del quiz |
| Vie 11 | 12:37 p. m. | Historia · apertura «Así se vive la Navidad en Clafemar» |
| Dom 13 | 7:07 p. m. | Reel · Antes de salir a la carretera |
| Lun 14 | 12:37 p. m. | Carrusel · Seguro de vida explicado en simple (azul) |
| Mar 15 | 12:37 p. m. | Historia · portada «Tus preguntas, nuestras respuestas» |
| Mié 16 | 7:07 p. m. | Historias · respuesta del mito + anuncio de mañana |
| Jue 17 | 7:07 p. m. | Carrusel · ¿Vienes a RD estas Navidades? (azul) |
| Sáb 19 | 12:37 p. m. | Historia · anuncio del lunes |
| Dom 20 | 7:07 p. m. | Reel · Accidente de tránsito: 4 pasos |
| Lun 21 | 12:37 p. m. | Carrusel · ¿Te vas de vacaciones? (Gris Niebla) |
| Mar 22 | 12:37 p. m. | Historia · anuncio de mañana |
| Mié 23 | 12:37 p. m. | Carrusel · Mascotas y fuegos artificiales (Gris Niebla) |
| Jue 24 | 9:07 a. m. | Historias · Feliz Nochebuena, Gracias, Horario |
| Vie 25 | 9:07 a. m. | Navidad (festivo, ya programado) |

## A mano desde el celular (solo las historias con sticker)
Las encuestas, los quiz, las cajas de preguntas y los stickers de enlace solo existen en la app. Publíquelas **antes** de la hora de la historia automática que les responde.

| Fecha | Historia | Sticker |
|---|---|---|
| Mié 9 | Compartir el reel del relanzamiento · `encuesta-de-viaje` | Encuesta: Dentro de RD / Fuera del país / Me quedo en casa |
| Jue 10 | Compartir el carrusel · `quiz` (antes de las 9 p. m.) | Quiz: Sí / No / No sé |
| Vie 11 | Fotos o video de la oficina, sin rostros · `cierre-con-enlace-a-whatsapp` | Enlace: wa.me/18095736655 «Cotiza tu seguro de viaje» |
| Sáb 12 | `caja-de-preguntas` | Preguntas |
| Mar 15 | `fondo-para-cada-respuesta` (una por pregunta) · `encuesta-de-vida` | Encuesta: Sí / No / No estoy seguro |
| Mié 16 | `mito-o-realidad` (antes de las 7 p. m.) | Quiz: Mito / Realidad (correcta: Mito) |
| Vie 18 | Compartir el carrusel del 17 · `compartir-el-carrusel` | Enlace a WhatsApp |
| Sáb 19 | `encuesta-casa-sola` | Encuesta: Sí / No |
| Mar 22 | `encuesta-mascotas` | Encuesta: Mucho / Un poco / Nada |
| Jue 24 | Video brindando, sin rostros · `caja-de-preguntas` | Preguntas |

Las historias automáticas se publican también en Facebook. Para las manuales: en Instagram, **Configuración → Compartir en otras apps → Facebook → Compartir historias automáticamente**.

## Regenerar las piezas
```
node programados/campana/generar.js         # carruseles, historias y calendario.json
node programados/campana/generar_reels.js   # reels (necesita ffmpeg)
```
Los textos y diseños están en `programados/campana/` (piezas.json, reels.json, plantilla.html, reel.html).

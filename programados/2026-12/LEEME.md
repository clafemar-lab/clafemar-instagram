# Campaña «Fiestas tranquilas» · 9 al 25 de diciembre de 2026

## Automático (Instagram)
Sale solo a la hora indicada **cuando tiene `"aprobado": true`** en `calendario.json`. GitHub revisa cada 15 minutos y publica cada pieza en la primera revisión a partir de su hora (hora de RD); puede salir entre 0 y 20 minutos después de la hora indicada.

| Fecha | Hora | Pieza |
|---|---|---|
| Jue 10 | 7:07 p. m. | Carrusel · 5 coberturas del seguro de viaje (azul) |
| Jue 10 | 9:07 p. m. | Historia · respuesta del quiz |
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
Las encuestas, los quiz, las cajas de preguntas y los stickers de enlace solo existen en la app. Hora sugerida (hora de RD) y la historia automática que les sigue:

| Fecha | Hora sugerida | Historia | Sticker | Después sale sola |
|---|---|---|---|---|
| Mié 9 | 7:30 p. m. | Compartir el reel del relanzamiento · `encuesta-de-viaje` | Encuesta: Dentro de RD / Fuera del país / Me quedo en casa | — |
| Jue 10 | 7:30 p. m. | Compartir el carrusel de las 7:07 · `quiz` | Quiz: Sí / No / No sé | Respuesta del quiz, 9:07 p. m. |
| Vie 11 | 12:30 p. m. | Fotos o video de la oficina, sin rostros · `cierre-con-enlace-a-whatsapp` | Enlace: wa.me/18095736655 «Cotiza tu seguro de viaje» | — |
| Sáb 12 | 10:00 a. m. | `caja-de-preguntas` (recoge preguntas hasta el lunes) | Preguntas | — |
| Mar 15 | 1:00 p. m. | `fondo-para-cada-respuesta` (una por pregunta), después de la portada de las 12:37 | — | — |
| Mar 15 | 7:30 p. m. | `encuesta-de-vida` | Encuesta: Sí / No / No estoy seguro | — |
| Mié 16 | 12:30 p. m. | `mito-o-realidad` | Quiz: Mito / Realidad (correcta: Mito) | Respuesta + anuncio de mañana, 7:07 p. m. |
| Vie 18 | 12:30 p. m. | Compartir el carrusel del 17 · `compartir-el-carrusel` | Enlace a WhatsApp | — |
| Sáb 19 | 10:00 a. m. | `encuesta-casa-sola` | Encuesta: Sí / No | Anuncio del lunes, 12:37 p. m. |
| Mar 22 | 10:00 a. m. | `encuesta-mascotas` | Encuesta: Mucho / Un poco / Nada | Anuncio de mañana, 12:37 p. m. |
| Jue 24 | 11:00 a. m. | Video brindando, sin rostros · `caja-de-preguntas`, después de las 3 historias de las 9:07 | Preguntas | — |

Facebook se alimenta compartiendo desde Instagram (Centro de cuentas → Compartir entre perfiles → Publicaciones, Historias y Reels). GitHub no publica directo en Facebook (`FACEBOOK_DIRECTO` apagado). Los reels salen sin audio.

## Regenerar las piezas
```
node programados/campana/generar.js         # carruseles, historias y calendario.json
node programados/campana/generar_reels.js   # reels (necesita ffmpeg)
```
Los textos y diseños están en `programados/campana/` (piezas.json, reels.json, plantilla.html, reel.html).

## Calendario del celular
Las historias a mano están en `manuales.json`. Al cambiarlo, GitHub regenera `calendario/clafemar_historias_a_mano.ics` y Google Calendar de clafemar@gmail.com, suscrito por URL, se actualiza solo (Google lo relee cada pocas horas). Los avisos de 1 hora y 5 minutos se configuran en las notificaciones del calendario «Clafemar · Historias a mano».

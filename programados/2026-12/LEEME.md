# Campaña «Fiestas tranquilas» · 9 al 25 de diciembre de 2026

## Automático (Instagram + Facebook)
Los carruseles salen solos a la hora indicada, en Instagram y en la página de Facebook, **cuando tienen `"aprobado": true`** en `calendario.json`.

| Fecha | Hora | Pieza |
|---|---|---|
| Jue 10 | 7:07 p. m. | Carrusel · 5 coberturas del seguro de viaje (7 láminas) |
| Lun 14 | 12:37 p. m. | Carrusel · Seguro de vida explicado en simple |
| Jue 17 | 7:07 p. m. | Carrusel · ¿Vienes a RD estas Navidades? |
| Lun 21 | 12:37 p. m. | Carrusel · ¿Te vas de vacaciones? Deja tu casa protegida |
| Mié 23 | 12:37 p. m. | Carrusel · Fuegos artificiales y mascotas |
| Vie 25 | 9:07 a. m. | Navidad (festivo, ya programado) |

## A mano desde el celular
**Reels** (`reels/`): Instagram no permite añadir su música por la vía automática. Publíquelos desde la app, elija una pieza instrumental suave de la biblioteca de audio, use la `_portada.jpg` como portada y active **«Compartir también en Facebook»**.

| Fecha | Hora | Reel |
|---|---|---|
| Dom 13 | 6–9 p. m. | Antes de salir a la carretera: 3 cosas de tu póliza (18 s) |
| Dom 20 | 6–9 p. m. | Accidente de tránsito: 4 pasos (24 s) |

**Historias** (`historias/`): las encuestas, quiz y cajas de preguntas solo existen en la app. Cada imagen deja libre el centro para el sticker.

| Fecha | Historias |
|---|---|
| Mié 9 | Compartir el reel del relanzamiento («Gracias por recibir nuestra nueva imagen») · `encuesta-de-viaje` + sticker Encuesta: Dentro de RD / Fuera del país / Me quedo en casa |
| Jue 10 | Compartir el carrusel · `quiz` + sticker Quiz: Sí / No / No sé · `respuesta-del-quiz` |
| Vie 11 | `apertura-detras-de-camara` · fotos o video de la oficina (sin rostros) · `cierre-con-enlace-a-whatsapp` + sticker Enlace: wa.me/18095736655, texto «Cotiza tu seguro de viaje» |
| Sáb 12 | `caja-de-preguntas` + sticker Preguntas |
| Mar 15 | `portada-de-respuestas` · `fondo-para-cada-respuesta` (uno por pregunta: compartir la respuesta encima) · `encuesta-de-vida` + Encuesta: Sí / No / No estoy seguro |
| Mié 16 | `mito-o-realidad` + Quiz: Mito / Realidad (correcta: Mito) · `respuesta` · `anuncio-de-manana` |
| Vie 18 | Compartir el carrusel del 17 · `compartir-el-carrusel` + sticker Enlace a WhatsApp |
| Sáb 19 | `encuesta-casa-sola` + Encuesta: Sí / No · `anuncio-del-lunes` |
| Mar 22 | `encuesta-mascotas` + Encuesta: Mucho / Un poco / Nada · `anuncio-de-manana` |
| Jue 24 (mañana) | `feliz-nochebuena` · foto del árbol de la oficina (o `gracias-si-no-tienen-foto-del-arbol`) · video brindando, sin rostros · `caja-de-preguntas` · `horario-y-mensaje` |

Para que las historias aparezcan también en Facebook: en Instagram, **Configuración → Compartir en otras apps → Facebook → Compartir historias automáticamente**.

## Regenerar las piezas
```
node programados/campana/generar.js         # carruseles, historias y calendario.json
node programados/campana/generar_reels.js   # reels (necesita ffmpeg)
```
Los textos y diseños están en `programados/campana/` (piezas.json, reels.json, plantilla.html, reel.html).

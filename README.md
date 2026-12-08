# Clafemar · Publicación automática de posts festivos en Instagram

Cada mañana (9:07 a. m., hora de República Dominicana) GitHub revisa si es feriado.
Si lo es, publica en Instagram la imagen y el texto de ese día. Si no, no hace nada.

**Solo se publican los 12 feriados nacionales y 3 festividades municipales de La Vega**: Inmaculada Concepción (8 de diciembre), inicio del Carnaval Vegano (febrero) y de las Fiestas Patronales Nuestra Señora de La Antigua (agosto). Los posts de seguros se publican a mano.

```
festivos/        plantilla del diseño, fechas y textos (festivos.json) y generador
publicaciones/   imágenes JPG y calendario.json de cada año (2026, 2027…)
scripts/         publicar.py (publica) y verificar_cuenta.py (prueba el token)
publicados.json  registro de lo publicado: evita publicar dos veces
.github/         las dos tareas automáticas
```

Tareas automáticas:
- **Publicar post festivo**: todos los días, a las 9:07 a. m.
- **Generar posts del próximo año**: cada 1 de noviembre crea las imágenes del año siguiente, con tiempo para revisarlas.

---

## Configuración (una sola vez)

### Parte A · Meta: obtener el token y el ID de Instagram

1. Entra a **business.facebook.com** con un usuario administrador del negocio.
   En **Configuración → Cuentas**, confirma que la **página de Facebook** y la **cuenta de Instagram** de Clafemar pertenecen a tu portafolio comercial.
2. Entra a **developers.facebook.com** → **Mis apps** → **Crear app**.
   Elige el tipo **Empresa (Business)** y vincúlala a tu portafolio comercial. Ponle un nombre, por ejemplo "Clafemar Publicador".
3. Vuelve a **business.facebook.com → Configuración → Usuarios → Usuarios del sistema → Agregar**.
   Ponle un nombre, como "Publicador Instagram", con rol **Administrador**.
4. En ese usuario del sistema, elige **Asignar activos** y asígnale:
   - la **app** que creaste,
   - la **página de Facebook**, con permiso para crear contenido,
   - la **cuenta de Instagram**, con permiso para crear contenido.
5. Pulsa **Generar nuevo token**, elige la app y la caducidad **Nunca**, y marca estos permisos:
   `instagram_basic`, `instagram_content_publish`, `pages_show_list`, `pages_read_engagement`, `business_management`.
   Copia el token. **Trátalo como una contraseña**: no lo envíes por correo ni por chat.
6. Obtén el **ID de Instagram**. En **developers.facebook.com/tools/explorer**, pega el token y consulta:
   `me/accounts?fields=name,instagram_business_account{id,username}`
   El número que aparece en `instagram_business_account → id` es tu **IG_USER_ID**.

Como la app solo publica en la cuenta de tu propio negocio, normalmente no necesita la revisión de Meta (App Review).

### Parte B · GitHub: subir el proyecto y guardar las claves

1. Crea una cuenta en **github.com** (si no tienes) y un **repositorio nuevo, público**, llamado `clafemar-instagram`.
   Debe ser público para que Meta pueda descargar las imágenes. Solo contiene las imágenes y textos festivos, nunca el token.
2. Sube **todo** el contenido de esta carpeta, incluida la carpeta oculta `.github`.
3. Ve a **Settings → Secrets and variables → Actions → New repository secret** y crea dos secretos:
   - `META_TOKEN` = el token del paso A5
   - `IG_USER_ID` = el número del paso A6
4. En la pestaña **Actions**, activa los flujos si GitHub lo pide.

### Parte C · Prueba sin publicar

En **Actions → Publicar post festivo → Run workflow**, escribe `2026-12-25` en la fecha, deja marcado **Simulacro** y ejecútalo. Debe mostrar:

```
2026-12-25: feriado «navidad»
  imagen pública: OK
  conexión con Instagram: OK (@cuenta_de_clafemar)
  (simulacro: no se publicó)
```

Si ves eso, todo está listo. La primera publicación real será el **25 de diciembre a las 9:07 a. m.**

---

## Posts programados (3 por semana)

Además de los festivos, la cuenta publica **3 posts por semana** a las 9:07 a. m.:

| Día | Tipo | Contenido |
|---|---|---|
| Martes | **Educa** | Consejos y dudas frecuentes sobre seguros |
| Jueves | **Protege** | Productos, con información de las aseguradoras |
| Sábado | **Conecta** | Marca, confianza y cercanía |

Si el día cae en festivo, el post se mueve al día siguiente.

**Nada se publica sin aprobación.** Cada mes tiene su carpeta, por ejemplo `programados/2027-01/`, con las imágenes y un `calendario.json`. Cada post trae `"aprobado": false` y solo sale cuando cambia a `true`.

**Cómo aprobar:**
- Lo más fácil: dile a Claude qué posts apruebas y él actualiza el archivo.
- En GitHub: abre `programados/AAAA-MM/calendario.json`, toca el lápiz ✏️, cambia `"aprobado": false` por `"aprobado": true` en los posts aprobados y pulsa **Commit changes**.

**Rutina mensual:**
1. Cerca del día 20, Claude prepara los posts del mes siguiente.
2. La Gerencia los revisa y aprueba antes del día 25.
3. Desde el día 1, salen solos en su fecha.

Para regenerar las imágenes después de cambiar un texto: `node programados/generar.js AAAA-MM`.

## Mantenimiento

- **Carnaval Vegano:** fecha fija, el primer domingo de febrero de cada año. No requiere revisión.
- **Fiestas Patronales de La Antigua:** automático. Cada lunes de julio la acción **Investigar fecha de las Patronales de La Antigua** busca en el sitio del Ayuntamiento el anuncio del día de inicio. Si lo encuentra y es otro día, lo guarda en `festivos/festivos.json` y regenera la imagen sola. Si no lo encuentra, se queda el primer lunes de agosto. Para revisarlo a mano: pestaña **Actions**, esa acción, **Run workflow**.

- **Cambiar un texto o un saludo:** edita `festivos/festivos.json` y vuelve a ejecutar **Generar posts del próximo año** con el año que corresponda.
- **Revisar el año siguiente:** cada noviembre aparecen en `publicaciones/AAAA/` las imágenes nuevas. Revísalas antes del 1 de enero.
- **Si una publicación falla**, GitHub envía un correo al dueño del repositorio. El post del día se puede reintentar con **Run workflow** desmarcando **Simulacro**.
- **Versión de la API de Meta:** el script usa la v26.0. Meta retira las versiones con el tiempo; si en el futuro aparece un error de versión, se cambia `GRAPH_VERSION` en `scripts/publicar.py`.

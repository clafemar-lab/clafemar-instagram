#!/usr/bin/env python3
"""Publica en Instagram los posts del día: festivos y programados aprobados.

1. Festivos: publicaciones/<año>/calendario.json (automáticos).
2. Programados: programados/<año-mes>/calendario.json, solo los que tienen
   "aprobado": true. Cada uno puede llevar "hora" (HH:MM, hora de RD): sale en
   la primera ejecución a partir de esa hora. "imagenes" (lista) publica un
   carrusel; "imagen" (una) publica una foto. "tipo": "historia" publica una
   historia (imagen) y "tipo": "reel" un reel ("video" y "portada"). Si hoy hay festivo, los
   programados del día no salen (el festivo tiene prioridad).
3. Facebook: apagado por decisión de la marca (Facebook se alimenta
   compartiendo desde Instagram). Con FACEBOOK_DIRECTO=si, cada post se
   publica también en la página (salvo "facebook": false); si falla,
   Instagram no se ve afectado y se reintenta en la siguiente ejecución.
Registra lo publicado en publicados.json para no repetir nunca un post.

Variables de entorno:
  META_TOKEN      token de acceso (usuario del sistema de Meta Business)
  IG_USER_ID      ID de la cuenta profesional de Instagram
  IMAGEN_BASE_URL dirección pública de la carpeta del repositorio
                  (p. ej. https://raw.githubusercontent.com/usuario/repo/main)
  GRAPH_VERSION   versión de la API de Meta (por defecto v26.0)
  FACEBOOK_DIRECTO  (opcional) "si" para publicar también en la página de Facebook
  FB_PAGE_ID      (opcional) ID de la página de Facebook; si falta, se busca
                  la página vinculada a la cuenta de Instagram

Uso:
  python scripts/publicar.py                 # publica si hoy es feriado
  python scripts/publicar.py --simulacro     # muestra qué haría, sin publicar
  python scripts/publicar.py --fecha 2026-12-25 --simulacro
"""
import argparse, datetime as dt, json, os, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path
from zoneinfo import ZoneInfo

RAIZ = Path(__file__).resolve().parent.parent
FACEBOOK_DIRECTO = os.environ.get("FACEBOOK_DIRECTO", "").strip().lower() in ("si", "sí", "1", "true")
REGISTRO = RAIZ / "publicados.json"
GRAPH = os.environ.get("GRAPH_BASE", "https://graph.facebook.com")
VERSION = os.environ.get("GRAPH_VERSION", "v26.0")


class ErrorMeta(Exception):
    pass


def api(metodo, ruta, **params):
    url = f"{GRAPH}/{VERSION}/{ruta}"
    datos = urllib.parse.urlencode(params).encode()
    if metodo == "GET":
        req = urllib.request.Request(f"{url}?{datos.decode()}")
    else:
        req = urllib.request.Request(url, data=datos, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        cuerpo = e.read().decode(errors="replace")
        # nunca imprimir el token
        raise ErrorMeta(f"Error de la API de Meta ({e.code}) en {metodo} {ruta}: {cuerpo}")


def imagen_accesible(url):
    try:
        req = urllib.request.Request(url, method="HEAD")
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status == 200
    except Exception:
        return False


def verificar(url):
    """En simulacro: comprueba la imagen y el token sin publicar nada."""
    token, ig = os.environ.get("META_TOKEN"), os.environ.get("IG_USER_ID")
    if url.startswith("http"):
        print("  imagen pública: " + ("OK" if imagen_accesible(url) else "NO ACCESIBLE"))
    if token and ig:
        u = api("GET", ig, fields="username", access_token=token).get("username")
        print(f"  conexión con Instagram: OK (@{u})")
    else:
        print("  conexión con Instagram: sin probar (faltan META_TOKEN / IG_USER_ID)")


def leer(ruta):
    return json.loads(ruta.read_text(encoding="utf-8")) if ruta.exists() else None


def posts_del_dia(hoy, ahora=None):
    festivos = leer(RAIZ / "publicaciones" / hoy[:4] / "calendario.json")
    if festivos is None:
        print(f"Aviso: no existe publicaciones/{hoy[:4]}/calendario.json (genera el año con  node festivos/generar.js {hoy[:4]})")
        festivos = []
    hoy_f = [dict(p, carpeta=f"publicaciones/{hoy[:4]}", origen="feriado") for p in festivos if p["fecha"] == hoy]
    prog = [p for p in (leer(RAIZ / "programados" / hoy[:7] / "calendario.json") or []) if p["fecha"] == hoy]
    if hoy_f:
        # Los festivos salen desde las 9:00 a. m. (hora de RD), aunque GitHub revise antes
        if ahora and any(p.get("hora", "09:00") > ahora for p in hoy_f):
            print(f"{hoy}: feriado; sale a partir de las 09:00 (ahora son las {ahora}).")
            return []
        for p in prog:
            print(f"{hoy}: «{p['id']}» no sale porque hoy es feriado. Muévelo a otra fecha.")
        return hoy_f
    listos = []
    for p in prog:
        if ahora and p.get("hora", "00:00") > ahora:
            print(f"{hoy}: «{p['id']}» sale a las {p['hora']} (ahora son las {ahora}).")
            continue
        if p.get("aprobado") is True:
            listos.append(dict(p, carpeta=f"programados/{hoy[:7]}", origen="programado"))
        else:
            print(f"{hoy}: «{p['id']}» está pendiente de aprobación. No se publica.")
    return listos


def subir_binario(url, ruta_local, token, extra=None):
    """Sube un archivo a los servidores de carga de Meta (rupload)."""
    datos = Path(ruta_local).read_bytes()
    cab = {"Authorization": f"OAuth {token}", "offset": "0", "file_size": str(len(datos))}
    cab.update(extra or {})
    req = urllib.request.Request(url, data=datos, method="POST", headers=cab)
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        raise ErrorMeta(f"Error al subir el video ({e.code}): {e.read().decode(errors='replace')}")


def esperar(cont, token, intentos=30):
    for _ in range(intentos):  # 10 s cada intento
        estado = api("GET", cont, fields="status_code", access_token=token).get("status_code")
        if estado == "FINISHED":
            return
        if estado in ("ERROR", "EXPIRED"):
            raise SystemExit(f"Meta no pudo procesar el contenido (estado {estado}).")
        time.sleep(10)
    raise SystemExit("Meta tardó demasiado en procesar el contenido.")


def publicar_instagram(urls, texto, token, ig, p=None):
    tipo = (p or {}).get("tipo")
    if tipo == "historia":
        cont = api("POST", f"{ig}/media", media_type="STORIES", image_url=urls[0], access_token=token)["id"]
    elif tipo == "reel":
        r = api("POST", f"{ig}/media", media_type="REELS", upload_type="resumable", caption=texto,
                cover_url=urls[0], share_to_feed="true", access_token=token)
        subir_binario(r["uri"], RAIZ / p["carpeta"] / p["video"], token)
        cont = r["id"]
        esperar(cont, token, intentos=60)
        media = api("POST", f"{ig}/media_publish", creation_id=cont, access_token=token)["id"]
        return media, api("GET", media, fields="permalink", access_token=token).get("permalink", "")
    elif len(urls) == 1:
        cont = api("POST", f"{ig}/media", image_url=urls[0], caption=texto, access_token=token)["id"]
    else:
        hijos = []
        for u in urls:
            h = api("POST", f"{ig}/media", image_url=u, is_carousel_item="true", access_token=token)["id"]
            esperar(h, token)
            hijos.append(h)
        cont = api("POST", f"{ig}/media", media_type="CAROUSEL", children=",".join(hijos),
                   caption=texto, access_token=token)["id"]
    esperar(cont, token)
    media = api("POST", f"{ig}/media_publish", creation_id=cont, access_token=token)["id"]
    enlace = api("GET", media, fields="permalink", access_token=token).get("permalink", "")
    return media, enlace


_PAGINA = {}


def pagina_facebook(token, ig):
    """Devuelve (id de la página, token de la página)."""
    if not _PAGINA:
        pid = os.environ.get("FB_PAGE_ID")
        cuentas = api("GET", "me/accounts", fields="id,access_token,instagram_business_account",
                      access_token=token).get("data", [])
        for c in cuentas:
            if (pid and c["id"] == pid) or (not pid and (c.get("instagram_business_account") or {}).get("id") == ig):
                _PAGINA.update(id=c["id"], token=c.get("access_token") or token)
                break
        else:
            raise ErrorMeta("No se encontró la página de Facebook vinculada a Instagram.")
    return _PAGINA["id"], _PAGINA["token"]


def publicar_facebook(urls, texto, token, ig, p=None):
    pid, ptoken = pagina_facebook(token, ig)
    tipo = (p or {}).get("tipo")
    if tipo == "historia":
        foto = api("POST", f"{pid}/photos", url=urls[0], published="false", access_token=ptoken)["id"]
        r = api("POST", f"{pid}/photo_stories", photo_id=foto, access_token=ptoken)
        return r.get("post_id") or foto
    if tipo == "reel":
        vid = api("POST", f"{pid}/video_reels", upload_phase="start", access_token=ptoken)["video_id"]
        subir_binario(f"https://rupload.facebook.com/video-upload/{VERSION}/{vid}", RAIZ / p["carpeta"] / p["video"], ptoken)
        api("POST", f"{pid}/video_reels", upload_phase="finish", video_id=vid, video_state="PUBLISHED",
            description=texto, access_token=ptoken)
        return vid
    if len(urls) == 1:
        r = api("POST", f"{pid}/photos", url=urls[0], message=texto, access_token=ptoken)
        return r.get("post_id") or r["id"]
    fotos = [api("POST", f"{pid}/photos", url=u, published="false", access_token=ptoken)["id"] for u in urls]
    adj = {f"attached_media[{i}]": json.dumps({"media_fbid": f}) for i, f in enumerate(fotos)}
    return api("POST", f"{pid}/feed", message=texto, access_token=ptoken, **adj)["id"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fecha", help="AAAA-MM-DD (por defecto, hoy en República Dominicana)")
    ap.add_argument("--simulacro", action="store_true", help="no publica, solo muestra")
    a = ap.parse_args()

    ahora_rd = dt.datetime.now(ZoneInfo("America/Santo_Domingo"))
    hoy = a.fecha or ahora_rd.date().isoformat()
    posts = posts_del_dia(hoy, None if a.fecha else ahora_rd.strftime("%H:%M"))
    if not posts:
        print(f"{hoy}: nada que publicar.")
        return

    registro = json.loads(REGISTRO.read_text(encoding="utf-8")) if REGISTRO.exists() else []
    base = os.environ.get("IMAGEN_BASE_URL", "").rstrip("/")
    token, ig = os.environ.get("META_TOKEN"), os.environ.get("IG_USER_ID")

    def guardar():
        REGISTRO.write_text(json.dumps(registro, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    for p in posts:
        archivos = p.get("imagenes") or [p.get("portada") or p["imagen"]]
        urls = [f"{base}/{p['carpeta']}/{urllib.parse.quote(f)}" for f in archivos]
        quiere_fb = FACEBOOK_DIRECTO and p.get("facebook", True)
        previo = next((r for r in registro if r["fecha"] == p["fecha"] and r["id"] == p["id"]), None)
        if previo and (not quiere_fb or previo.get("facebook") not in ("pendiente",) or a.simulacro):
            if previo.get("facebook") == "pendiente" and a.simulacro:
                print(f"{hoy}: «{p['id']}» ya está en Instagram; Facebook pendiente (se reintentará).")
            else:
                print(f"{hoy}: «{p['id']}» ya fue publicado. Se omite.")
            continue

        clase = {"historia": "historia", "reel": "reel"}.get(p.get("tipo"), f"{len(urls)} {'imágenes' if len(urls) > 1 else 'imagen'}")
        print(f"{hoy}: {p['origen']} «{p['id']}» ({clase})")
        if p.get("video"):
            print(f"  video: {p['carpeta']}/{p['video']}")
        for u in urls:
            print(f"  imagen: {u}")
        print("  texto:\n" + "\n".join("    " + l for l in p["texto"].splitlines()))
        if a.simulacro:
            for u in urls:
                verificar(u) if u == urls[0] else print("  imagen pública: " + ("OK" if imagen_accesible(u) else "NO ACCESIBLE"))
            print(f"  Facebook: {'sí' if quiere_fb else 'no'}")
            print("  (simulacro: no se publicó)")
            continue

        if not token or not ig or not base:
            raise SystemExit("Faltan META_TOKEN, IG_USER_ID o IMAGEN_BASE_URL.")
        for u in urls:
            if not imagen_accesible(u):
                raise SystemExit(f"La imagen no es accesible públicamente: {u}")

        if previo is None:
            try:
                media, enlace = publicar_instagram(urls, p["texto"], token, ig, p)
            except ErrorMeta as e:
                raise SystemExit(str(e))
            previo = {"fecha": p["fecha"], "id": p["id"], "media_id": media, "enlace": enlace,
                      "publicado": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")}
            registro.append(previo)
            guardar()
            print(f"  Instagram: publicado {enlace or media}")

        if quiere_fb:
            try:
                previo["facebook"] = publicar_facebook(urls, p["texto"], token, ig, p)
                print(f"  Facebook: publicado ({previo['facebook']})")
            except ErrorMeta as e:
                previo["facebook"] = "pendiente"
                print(f"  Facebook: NO publicado, se reintentará en la próxima ejecución de hoy.\n    {e}")
            guardar()


if __name__ == "__main__":
    main()

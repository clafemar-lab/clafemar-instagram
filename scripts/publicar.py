#!/usr/bin/env python3
"""Publica en Instagram los posts del día: festivos y programados aprobados.

1. Festivos: publicaciones/<año>/calendario.json (automáticos).
2. Programados: programados/<año-mes>/calendario.json, solo los que tienen
   "aprobado": true. Si hoy hay festivo, los programados del día no salen
   (el festivo tiene prioridad); muévelos a otra fecha.
Registra lo publicado en publicados.json para no repetir nunca un post.

Variables de entorno:
  META_TOKEN      token de acceso (usuario del sistema de Meta Business)
  IG_USER_ID      ID de la cuenta profesional de Instagram
  IMAGEN_BASE_URL dirección pública de la carpeta del repositorio
                  (p. ej. https://raw.githubusercontent.com/usuario/repo/main)
  GRAPH_VERSION   versión de la API de Meta (por defecto v26.0)

Uso:
  python scripts/publicar.py                 # publica si hoy es feriado
  python scripts/publicar.py --simulacro     # muestra qué haría, sin publicar
  python scripts/publicar.py --fecha 2026-12-25 --simulacro
"""
import argparse, datetime as dt, json, os, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path
from zoneinfo import ZoneInfo

RAIZ = Path(__file__).resolve().parent.parent
REGISTRO = RAIZ / "publicados.json"
GRAPH = os.environ.get("GRAPH_BASE", "https://graph.facebook.com")
VERSION = os.environ.get("GRAPH_VERSION", "v26.0")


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
        raise SystemExit(f"Error de la API de Meta ({e.code}) en {metodo} {ruta}: {cuerpo}")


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


def posts_del_dia(hoy):
    festivos = leer(RAIZ / "publicaciones" / hoy[:4] / "calendario.json")
    if festivos is None:
        print(f"Aviso: no existe publicaciones/{hoy[:4]}/calendario.json (genera el año con  node festivos/generar.js {hoy[:4]})")
        festivos = []
    hoy_f = [dict(p, carpeta=f"publicaciones/{hoy[:4]}", origen="feriado") for p in festivos if p["fecha"] == hoy]
    prog = [p for p in (leer(RAIZ / "programados" / hoy[:7] / "calendario.json") or []) if p["fecha"] == hoy]
    if hoy_f:
        for p in prog:
            print(f"{hoy}: «{p['id']}» no sale porque hoy es feriado. Muévelo a otra fecha.")
        return hoy_f
    listos = []
    for p in prog:
        if p.get("aprobado") is True:
            listos.append(dict(p, carpeta=f"programados/{hoy[:7]}", origen="programado"))
        else:
            print(f"{hoy}: «{p['id']}» está pendiente de aprobación. No se publica.")
    return listos


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fecha", help="AAAA-MM-DD (por defecto, hoy en República Dominicana)")
    ap.add_argument("--simulacro", action="store_true", help="no publica, solo muestra")
    a = ap.parse_args()

    hoy = a.fecha or dt.datetime.now(ZoneInfo("America/Santo_Domingo")).date().isoformat()
    posts = posts_del_dia(hoy)
    if not posts:
        print(f"{hoy}: nada que publicar.")
        return

    registro = json.loads(REGISTRO.read_text(encoding="utf-8")) if REGISTRO.exists() else []
    hechos = {(r["fecha"], r["id"]) for r in registro}
    base = os.environ.get("IMAGEN_BASE_URL", "").rstrip("/")

    for p in posts:
        if (p["fecha"], p["id"]) in hechos:
            print(f"{hoy}: «{p['id']}» ya fue publicado. Se omite.")
            continue
        url = f"{base}/{p['carpeta']}/{urllib.parse.quote(p['imagen'])}"
        print(f"{hoy}: {p['origen']} «{p['id']}»\n  imagen: {url}\n  texto:\n" + "\n".join("    " + l for l in p["texto"].splitlines()))
        if a.simulacro:
            verificar(url)
            print("  (simulacro: no se publicó)")
            continue

        token, ig = os.environ.get("META_TOKEN"), os.environ.get("IG_USER_ID")
        if not token or not ig or not base:
            raise SystemExit("Faltan META_TOKEN, IG_USER_ID o IMAGEN_BASE_URL.")
        if not imagen_accesible(url):
            raise SystemExit(f"La imagen no es accesible públicamente: {url}")

        cont = api("POST", f"{ig}/media", image_url=url, caption=p["texto"], access_token=token)["id"]
        for _ in range(30):  # hasta ~5 minutos
            estado = api("GET", cont, fields="status_code", access_token=token).get("status_code")
            if estado == "FINISHED":
                break
            if estado in ("ERROR", "EXPIRED"):
                raise SystemExit(f"Meta no pudo procesar la imagen (estado {estado}).")
            time.sleep(10)
        else:
            raise SystemExit("Meta tardó demasiado en procesar la imagen.")

        media = api("POST", f"{ig}/media_publish", creation_id=cont, access_token=token)["id"]
        enlace = api("GET", media, fields="permalink", access_token=token).get("permalink", "")
        registro.append({"fecha": p["fecha"], "id": p["id"], "media_id": media, "enlace": enlace,
                         "publicado": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")})
        REGISTRO.write_text(json.dumps(registro, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"  Publicado: {enlace or media}")


if __name__ == "__main__":
    main()

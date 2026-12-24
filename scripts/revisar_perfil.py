"""Revisa el perfil de Instagram (solo lectura): datos del perfil y publicaciones visibles.

Las publicaciones archivadas no aparecen en la API, así que la lista muestra
exactamente lo que se ve en la cuadrícula.

Uso:  META_TOKEN=xxxx IG_USER_ID=yyyy python scripts/revisar_perfil.py
"""
import json, os, sys, urllib.parse, urllib.request

GRAPH = os.environ.get("GRAPH_BASE", "https://graph.facebook.com")
VERSION = os.environ.get("GRAPH_VERSION", "v26.0")


def get(url, params=None):
    if params:
        url += "?" + urllib.parse.urlencode(params)
    with urllib.request.urlopen(url, timeout=30) as r:
        return json.load(r)


def main():
    token, ig = os.environ.get("META_TOKEN"), os.environ.get("IG_USER_ID")
    if not token or not ig:
        sys.exit("Faltan META_TOKEN o IG_USER_ID.")
    base = f"{GRAPH}/{VERSION}/{ig}"
    perfil = get(base, {"fields": "username,name,biography,website,media_count,followers_count,follows_count",
                        "access_token": token})
    medios, url = [], f"{base}/media"
    params = {"fields": "id,caption,timestamp,media_type,media_product_type,permalink,thumbnail_url,media_url,like_count,comments_count",
              "limit": 100, "access_token": token}
    while url:
        page = get(url, params)
        medios += page.get("data", [])
        url, params = page.get("paging", {}).get("next"), None
    for m in medios:  # por seguridad, descarta cualquier URL que contenga el token
        for k in ("media_url", "thumbnail_url"):
            if token in (m.get(k) or ""):
                m.pop(k)
    try:
        perms = get(f"{GRAPH}/{VERSION}/me/permissions", {"access_token": token})
        print("PERMISOS: " + ", ".join(f"{x['permission']}={x['status']}" for x in perms.get("data", [])))
    except Exception as e:
        print(f"PERMISOS: no disponible ({type(e).__name__})")
    try:
        paginas = get(f"{GRAPH}/{VERSION}/me/accounts", {"fields": "id,name,link,username,access_token", "access_token": token})
        for pg in paginas.get("data", []):
            print(f"PAGINA FACEBOOK: {pg.get('name')} | {pg.get('link')} | {pg.get('username')}")
            try:  # últimas publicaciones de la página (nunca se imprime el token)
                ptok = pg.get("access_token") or token
                posts = get(f"{GRAPH}/{VERSION}/{pg['id']}/posts", {"fields": "created_time,message,permalink_url", "limit": "8", "access_token": ptok})
                for x in posts.get("data", []):
                    msg = (x.get("message") or "").replace("\n", " ")[:90]
                    print(f"  FB {x.get('created_time','')[:16]} {x.get('permalink_url','')}\n     {msg}")
            except Exception as e:
                print(f"  FB publicaciones: no disponible ({type(e).__name__}: {str(e)[:150]})")
    except Exception as e:
        print(f"PAGINA FACEBOOK: no disponible ({type(e).__name__})")
    print("PERFIL")
    for k in ("username", "name", "biography", "website", "media_count", "followers_count", "follows_count"):
        print(f"  {k}: {perfil.get(k)}")
    print(f"\nPUBLICACIONES VISIBLES: {len(medios)} (de la más reciente a la más antigua)")
    for i, m in enumerate(medios, 1):
        cap = (m.get("caption") or "").replace("\n", " ")[:900 if os.environ.get("DETALLE") == "1" else 140]
        print(f"{i:3}. {m['timestamp'][:10]} {m.get('media_product_type','')}/{m.get('media_type','')} {m.get('permalink','')} me_gusta={m.get('like_count','?')} comentarios={m.get('comments_count','?')}\n     {cap}")
    if os.environ.get("HOJA") == "1":
        hoja(medios, lado=300 if os.environ.get("DETALLE") == "1" else 150)
    with open("perfil_instagram.json", "w", encoding="utf-8") as f:
        json.dump({"perfil": perfil, "publicaciones": medios}, f, ensure_ascii=False, indent=1)


def hoja(medios, lado=150, cols=10):
    """Imprime en el registro una hoja de miniaturas numeradas (JPG en base64)."""
    import base64, io
    from PIL import Image, ImageDraw
    filas = (len(medios) + cols - 1) // cols
    img = Image.new("RGB", (cols * lado, filas * lado), "white")
    d = ImageDraw.Draw(img)
    for i, m in enumerate(medios):
        x, y = (i % cols) * lado, (i // cols) * lado
        url = m.get("thumbnail_url") or m.get("media_url")
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                t = Image.open(io.BytesIO(r.read())).convert("RGB")
            t.thumbnail((lado, lado))
            img.paste(t, (x, y))
        except Exception:
            d.rectangle([x, y, x + lado - 1, y + lado - 1], fill="#cccccc")
        d.rectangle([x, y, x + 34, y + 20], fill="black")
        d.text((x + 4, y + 4), str(i + 1), fill="white")
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=70)
    b = base64.b64encode(buf.getvalue()).decode()
    print("HOJA_INICIO")
    for k in range(0, len(b), 8000):
        print(b[k:k + 8000])
    print("HOJA_FIN")


if __name__ == "__main__":
    main()

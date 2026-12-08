#!/usr/bin/env python3
"""Investiga en el sitio del Ayuntamiento de La Vega el día de inicio de las
Fiestas Patronales Nuestra Señora de La Antigua del año indicado.

Busca noticias del Ayuntamiento cuyo título hable del inicio o de la
coronación de la reina de esas fiestas, y toma la fecha publicada.
Si la encuentra y es distinta de la programada, la escribe en
festivos/festivos.json (campo "fechas" de "patronales-la-antigua").

Uso:  python scripts/buscar_patronales.py [AAAA] [--solo-mostrar]
Salida: imprime FECHA=AAAA-MM-DD y CAMBIO=si|no (para GitHub Actions).
"""
import datetime as dt, html, json, re, sys, urllib.parse, urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SITIO = "https://ayuntamientolavega.gob.do"
MESES = {m: i + 1 for i, m in enumerate("enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split())}
INICIO = re.compile(r"inici|coronaci|apertura|arranc", re.I)


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (clafemar-bot)"})
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.read().decode("utf-8", "replace")


def fecha_publicada(pagina):
    # El sitio muestra la fecha así: «agosto 3, 2026» justo después del título
    m = re.search(r"\b(" + "|".join(MESES) + r")\s+(\d{1,2}),\s+(20\d\d)\b", pagina, re.I)
    return dt.date(int(m.group(3)), MESES[m.group(1).lower()], int(m.group(2))) if m else None


def buscar(anio):
    candidatos = []
    for q in (f"patronales antigua {anio}", "patronales antigua"):
        pagina = get(f"{SITIO}/?s={urllib.parse.quote(q)}")
        for href, titulo in re.findall(r'<a[^>]+href="(https://ayuntamientolavega\.gob\.do/[^"]+)"[^>]*>([^<]{10,200})</a>', pagina):
            t = html.unescape(titulo).strip()
            if "antigua" in t.lower() and "patronal" in t.lower() and str(anio) in t and INICIO.search(t):
                candidatos.append((href, t))
    vistos, fechas = set(), []
    for href, t in candidatos:
        if href in vistos:
            continue
        vistos.add(href)
        f = fecha_publicada(get(href))
        if f and f.year == anio and f.month in (7, 8, 9):
            fechas.append((f, t, href))
    return min(fechas) if fechas else None


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    anio = int(args[0]) if args else dt.date.today().year
    hallado = buscar(anio)
    if not hallado:
        print(f"Sin anuncio de inicio de las patronales {anio} todavía. Se mantiene la fecha programada.")
        print("CAMBIO=no")
        return
    f, titulo, url = hallado
    print(f"Inicio encontrado: {f.isoformat()} · «{titulo}»\n{url}")
    print(f"FECHA={f.isoformat()}")
    ruta = RAIZ / "festivos" / "festivos.json"
    datos = json.loads(ruta.read_text(encoding="utf-8"))
    e = next(x for x in datos if x["id"] == "patronales-la-antigua")
    if e.setdefault("fechas", {}).get(str(anio)) == f.isoformat():
        print("Ya estaba registrada.\nCAMBIO=no")
        return
    if "--solo-mostrar" in sys.argv:
        print("CAMBIO=no (solo mostrar)")
        return
    e["fechas"][str(anio)] = f.isoformat()
    ruta.write_text(json.dumps(datos, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("CAMBIO=si")


if __name__ == "__main__":
    main()

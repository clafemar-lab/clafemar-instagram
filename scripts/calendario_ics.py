#!/usr/bin/env python3
"""Genera calendario/clafemar_historias_a_mano.ics con todas las historias que se suben a mano.

Lee programados/<año-mes>/manuales.json (una lista "manuales" con fecha, hora en hora de RD,
titulo, instrucciones e imagen relativa a esa carpeta). Cada evento lleva dos avisos:
1 hora y 5 minutos antes. El iPhone suscrito a la dirección pública del archivo se
actualiza solo cada vez que cambia.
"""
import datetime as dt, json, urllib.parse
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
BASE = "https://raw.githubusercontent.com/clafemar-lab/clafemar-instagram/main/"
SALIDA = RAIZ / "calendario" / "clafemar_historias_a_mano.ics"
RD = dt.timedelta(hours=4)  # República Dominicana: UTC-4 todo el año


def esc(t):
    return t.replace("\\", "\\\\").replace(",", "\\,").replace(";", "\\;").replace("\n", "\\n")


def plegar(linea):
    b, partes = linea.encode(), []
    while len(b) > 73:
        i = 73
        while (b[i] & 0xC0) == 0x80:
            i -= 1
        partes.append(b[:i].decode())
        b = b[i:]
    partes.append(b.decode())
    return "\r\n ".join(partes)


def main():
    lineas = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Clafemar//Historias a mano//ES",
              "CALSCALE:GREGORIAN", "METHOD:PUBLISH", "X-WR-CALNAME:Clafemar · Historias a mano",
              "X-WR-TIMEZONE:America/Santo_Domingo", "REFRESH-INTERVAL;VALUE=DURATION:PT6H",
              "X-PUBLISHED-TTL:PT6H"]
    sello = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    total = 0
    for archivo in sorted(RAIZ.glob("programados/*/manuales.json")):
        datos = json.loads(archivo.read_text(encoding="utf-8"))
        carpeta = archivo.parent.relative_to(RAIZ).as_posix()
        for m in datos["manuales"]:
            ini = dt.datetime.fromisoformat(f"{m['fecha']}T{m['hora']}") + RD
            fin = ini + dt.timedelta(minutes=15)
            img = BASE + urllib.parse.quote(f"{carpeta}/{m['imagen']}") if m.get("imagen") else ""
            desc = m["instrucciones"]
            if img:
                desc += "\n\nImagen: " + img
            if datos.get("guia"):
                desc += "\nGuía: " + datos["guia"]
            lineas += ["BEGIN:VEVENT", f"UID:clafemar-manual-{m['id']}@clafemar", f"DTSTAMP:{sello}",
                       f"DTSTART:{ini:%Y%m%dT%H%M%SZ}", f"DTEND:{fin:%Y%m%dT%H%M%SZ}",
                       plegar("SUMMARY:" + esc("Instagram · " + m["titulo"])),
                       plegar("DESCRIPTION:" + esc(desc)), "LOCATION:Instagram @clafemar"]
            if img:
                lineas.append(plegar("URL:" + img))
            for gatillo, texto in (("-PT1H", "En 1 hora: "), ("-PT5M", "En 5 minutos: ")):
                lineas += ["BEGIN:VALARM", "ACTION:DISPLAY", f"TRIGGER:{gatillo}",
                           plegar("DESCRIPTION:" + esc(texto + m["titulo"])), "END:VALARM"]
            lineas.append("END:VEVENT")
            total += 1
    lineas.append("END:VCALENDAR")
    SALIDA.parent.mkdir(exist_ok=True)
    nuevo = "\r\n".join(lineas) + "\r\n"
    # No reescribir si solo cambiaría el sello de tiempo
    if SALIDA.exists():
        viejo = SALIDA.read_text(encoding="utf-8")
        quitar = lambda t: "\n".join(l for l in t.splitlines() if not l.startswith("DTSTAMP"))
        if quitar(viejo) == quitar(nuevo):
            print(f"Calendario sin cambios ({total} eventos).")
            return
    SALIDA.write_text(nuevo, encoding="utf-8", newline="")
    print(f"Calendario actualizado: {total} eventos.")


if __name__ == "__main__":
    main()

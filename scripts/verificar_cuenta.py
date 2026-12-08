#!/usr/bin/env python3
"""Verifica el token de Meta y muestra el ID de la cuenta de Instagram vinculada.

Uso:  META_TOKEN=xxxx python scripts/verificar_cuenta.py
El token se lee de la variable de entorno; no lo escribas en archivos.
"""
import json, os, urllib.parse, urllib.request, urllib.error
V = os.environ.get("GRAPH_VERSION", "v26.0")
t = os.environ.get("META_TOKEN") or exit("Define META_TOKEN.")
q = urllib.parse.urlencode({"fields": "name,instagram_business_account{id,username}", "access_token": t})
try:
    d = json.load(urllib.request.urlopen(f"https://graph.facebook.com/{V}/me/accounts?{q}", timeout=30))
except urllib.error.HTTPError as e:
    exit(f"El token no funciona ({e.code}): {e.read().decode(errors='replace')}")
for pag in d.get("data", []):
    ig = pag.get("instagram_business_account")
    print(f"Página: {pag['name']}\n  Instagram: " + (f"@{ig['username']}  ->  IG_USER_ID = {ig['id']}" if ig else "sin cuenta vinculada"))
if not d.get("data"):
    print("El token no tiene acceso a ninguna página. Revisa los permisos y los activos asignados.")

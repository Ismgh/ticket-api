"""
Route ReDoc personnalisée pour afficher la doc API.

Problème avec Docker :
  Par défaut, FastAPI sert ReDoc avec une URL relative vers /openapi.json.
  Quand l’app tourne dans un conteneur, request.base_url peut pointer vers
  l’IP du conteneur (ex. 172.18.0.2) ou le nom du service (ex. api:8000).
  Le navigateur, lui, ouvre http://localhost:8000/redoc : il ne peut pas
  charger /openapi.json si l’URL générée pointe vers le conteneur, donc
  la page ReDoc reste blanche et aucune requête vers openapi.json n’apparaît.

Solution :
  On sert une seule page HTML qui contient le schéma OpenAPI en inline
  (dans un <script type="application/json">). Plus besoin de requête
  séparée : ReDoc reçoit le schéma directement dans la page. Ça fonctionne
  que l’app tourne en local ou dans Docker.
"""
# ruff: noqa: E501  # lignes longues dans le template HTML (URLs, attributs)

import json

from fastapi.responses import HTMLResponse


def get_redoc_html_inline(app) -> HTMLResponse:
    """
    Génère la page ReDoc avec le schéma OpenAPI intégré dans le HTML.

    Utilisé comme corps de la route GET /redoc pour éviter les problèmes
    de résolution d’URL quand l’API est servie derrière Docker (ou un proxy).
    """
    spec = app.openapi()
    # Échapper </ pour ne pas fermer la balise <script> dans le HTML
    spec_json = json.dumps(spec).replace("</", "<\\/")

    html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8"/>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <link href="https://fonts.googleapis.com/css?family=Montserrat:300,400,700|Roboto:300,400,700" rel="stylesheet">
    <link rel="shortcut icon" href="https://fastapi.tiangolo.com/img/favicon.png">
    <title>{app.title} - ReDoc</title>
    <style>body {{ margin: 0; padding: 0; }}</style>
</head>
<body>
    <div id="redoc-container"></div>
    <script type="application/json" id="openapi-spec">{spec_json}</script>
    <script src="https://cdn.jsdelivr.net/npm/redoc@2/bundles/redoc.standalone.js"></script>
    <script>
        var spec = JSON.parse(document.getElementById("openapi-spec").textContent);
        Redoc.init(spec, {{}}, document.getElementById("redoc-container"));
    </script>
</body>
</html>"""
    return HTMLResponse(html)

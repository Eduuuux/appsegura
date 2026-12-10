"""AppSegura - Formativa 3 OCY1102.

Pequeño servicio web en Flask que expone métricas para Prometheus
y escribe logs en formato JSON para ser leídos por Logstash/Kibana.
"""

import json
import logging
import os
from datetime import datetime, timezone

from flask import Flask, jsonify, request
from prometheus_client import CONTENT_TYPE_LATEST, Counter, generate_latest

LOG_DIR = os.environ.get("LOG_DIR", "logs")
os.makedirs(LOG_DIR, exist_ok=True)


class JsonFormatter(logging.Formatter):
    """Formatea cada registro de log como una línea JSON."""

    def format(self, record):
        data = {
            "@timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "service": "appsegura",
            "message": record.getMessage(),
        }
        return json.dumps(data, ensure_ascii=False)


logger = logging.getLogger("appsegura")
logger.setLevel(logging.INFO)
for handler in (
    logging.StreamHandler(),
    logging.FileHandler(os.path.join(LOG_DIR, "app.log"), encoding="utf-8"),
):
    handler.setFormatter(JsonFormatter())
    logger.addHandler(handler)

app = Flask(__name__)

# Métrica que Prometheus consultará con la query: http_requests_total
REQUESTS = Counter(
    "http_requests_total",
    "Total de peticiones HTTP recibidas",
    ["method", "endpoint", "status"],
)


@app.after_request
def registrar_peticion(response):
    """Cuenta cada petición, la registra en el log y agrega cabeceras de seguridad."""
    if request.path != "/metrics":
        REQUESTS.labels(request.method, request.path, response.status_code).inc()
        nivel = logging.ERROR if response.status_code >= 500 else logging.INFO
        logger.log(nivel, f"{request.method} {request.path} -> {response.status_code}")

    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Content-Security-Policy"] = "default-src 'self'"
    return response


@app.route("/")
def inicio():
    """Endpoint principal."""
    return jsonify(app="appsegura", mensaje="Hola desde AppSegura")


@app.route("/salud")
def salud():
    """Endpoint de health check."""
    return jsonify(estado="ok")


@app.route("/error")
def error():
    """Simula un error interno para generar logs de nivel ERROR."""
    return jsonify(error="Error simulado"), 500


@app.route("/metrics")
def metrics():
    """Expone las métricas en formato Prometheus."""
    return generate_latest(), 200, {"Content-Type": CONTENT_TYPE_LATEST}


if __name__ == "__main__":
    logger.info("Iniciando AppSegura en el puerto 5000")
    app.run(host="0.0.0.0", port=5000)

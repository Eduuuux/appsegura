## @file app.py
#  @brief Servicio web AppSegura - Formativa 3 OCY1102.
#
#  Pequeño servicio web en Flask que expone métricas para Prometheus
#  y escribe logs en formato JSON para ser leídos por Logstash/Kibana.
#
#  @author Eduardo Paredes
#  @version 1.0
#  @date 2026-12-09

import json
import logging
import os
from datetime import datetime, timezone

from flask import Flask, jsonify, request
from prometheus_client import CONTENT_TYPE_LATEST, Counter, generate_latest

## Carpeta donde se escriben los logs (configurable con la variable LOG_DIR).
LOG_DIR = os.environ.get("LOG_DIR", "logs")
os.makedirs(LOG_DIR, exist_ok=True)


## @brief Formateador de logs en formato JSON.
#
#  Convierte cada registro de log en una línea JSON con los campos
#  @c \@timestamp, @c level, @c service y @c message, lista para
#  ser indexada por Logstash/Elasticsearch.
class JsonFormatter(logging.Formatter):

    ## @brief Formatea un registro de log como JSON.
    #  @param record Registro de log generado por el módulo logging.
    #  @return Cadena JSON con los datos del registro.
    def format(self, record):
        data = {
            "@timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "service": "appsegura",
            "message": record.getMessage(),
        }
        return json.dumps(data, ensure_ascii=False)


## Logger principal de la aplicación (salida por consola y archivo).
logger = logging.getLogger("appsegura")
logger.setLevel(logging.INFO)
for handler in (
    logging.StreamHandler(),
    logging.FileHandler(os.path.join(LOG_DIR, "app.log"), encoding="utf-8"),
):
    handler.setFormatter(JsonFormatter())
    logger.addHandler(handler)

## Instancia de la aplicación Flask.
app = Flask(__name__)

## Contador de peticiones HTTP (query PromQL: http_requests_total).
REQUESTS = Counter(
    "http_requests_total",
    "Total de peticiones HTTP recibidas",
    ["method", "endpoint", "status"],
)


## @brief Hook que se ejecuta después de cada petición.
#
#  Incrementa la métrica @c http_requests_total, registra la petición
#  en el log (nivel ERROR si el código es 5xx) y agrega cabeceras
#  HTTP de seguridad a la respuesta.
#  @param response Respuesta HTTP generada por Flask.
#  @return La misma respuesta, con las cabeceras de seguridad agregadas.
@app.after_request
def registrar_peticion(response):
    if request.path != "/metrics":
        REQUESTS.labels(request.method, request.path, response.status_code).inc()
        nivel = logging.ERROR if response.status_code >= 500 else logging.INFO
        logger.log(nivel, f"{request.method} {request.path} -> {response.status_code}")

    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Content-Security-Policy"] = "default-src 'self'"
    return response


## @brief Endpoint principal (GET /).
#  @return JSON con el nombre de la aplicación y un mensaje de bienvenida.
@app.route("/")
def inicio():
    return jsonify(app="appsegura", mensaje="Hola desde AppSegura")


## @brief Endpoint de health check (GET /salud).
#  @return JSON con el estado del servicio.
@app.route("/salud")
def salud():
    return jsonify(estado="ok")


## @brief Simula un error interno (GET /error).
#
#  Se usa para generar logs de nivel ERROR y probar los filtros en Kibana.
#  @return JSON de error con código HTTP 500.
@app.route("/error")
def error():
    return jsonify(error="Error simulado"), 500


## @brief Expone las métricas en formato Prometheus (GET /metrics).
#  @return Texto con las métricas y el Content-Type de Prometheus.
@app.route("/metrics")
def metrics():
    return generate_latest(), 200, {"Content-Type": CONTENT_TYPE_LATEST}


if __name__ == "__main__":
    logger.info("Iniciando AppSegura en el puerto 5000")
    app.run(host="0.0.0.0", port=5000)

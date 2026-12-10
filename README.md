# AppSegura - Formativa 3 OCY1102

Servicio web en Python/Flask desarrollado para integrar buenas prácticas de
desarrollo seguro: control de versiones con Git, CI/CD con Jenkins,
dependencias con pipenv, contenedores Docker, documentación con Doxygen y
observabilidad con Prometheus, Grafana y Kibana.

## Endpoints

| Ruta       | Descripción                                    |
|------------|------------------------------------------------|
| `/`        | Mensaje de bienvenida                          |
| `/salud`   | Health check del servicio                      |
| `/error`   | Simula un error 500 (genera logs nivel ERROR)  |
| `/metrics` | Métricas en formato Prometheus                 |

## Ejecución

```
docker build -t appsegura .
docker run -p 5000:5000 appsegura
```

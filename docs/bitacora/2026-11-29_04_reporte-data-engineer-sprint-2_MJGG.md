# Bitácora 04 · Reporte de ejecución · Data Engineer · Sprint 2

**Proyecto:** MLOps Green Data  
**Fecha:** 2026-11-29  
**Rol:** Data Engineer (DE)  
**Iniciales:** MJGG  
**Sprint:** 2 (1–5 dic) · Servicio y monitoreo  
**Rama:** `claude/project-thread-itebur` · **PR:** [#10](https://github.com/IscoAmariles/MLOps/pull/10), directo a `main` (fusionado)  
**Origen:** pendientes del DE en la [bitácora 03](2026-11-26_03_seguimiento-scrum-master-sprint-1_FJAJ.md), sección 5

## 1. Resultado por pendiente

| Pendiente | Qué se hizo | Evidencia | Estado |
|---|---|---|---|
| Review PR #2: niveles de ingreso repetidos | `api/main.py` arma el tipo de `income_level` desde `config.INCOME_LEVELS` | `api/main.py` | Hecho |
| Review PR #2: tabla D1–D6 | La columna dice "Propuesta" hasta el Planning | `README.md` | Hecho |
| Review PR #2: bitácora 01 | PR #2 marcado como fusionado; sin el pendiente de cambiar la base a `dev` | Bitácora 01 | Hecho |
| 17.1 API completa | `/predict` llama a `predict_segment()` (importado en `api.main`); `/metrics` con `green_data_prediction_count_total` y `green_data_segment_predictions_total{segment}`; log en `config.PREDICTIONS_LOG_PATH` solo con predicciones válidas; 503 si el modelo falla | `api/main.py` | Hecho |
| 17.3 Tests de la API (MLE) | Se incluye el commit de Jean (`354fce4`, el mismo del PR #8) y se quitan los `xfail` estrictos, que ahora pasan | `tests/test_api.py` | Hecho |
| 17.4 Tests de `data.py` | Archivo faltante, columna faltante, archivo vacío, solo encabezado, nulos, `Country_Code` duplicado y snapshot real con 20 filas | `tests/test_data.py` (8 tests) | Hecho |
| 20.2 CI | Workflow en push y PR: Python 3.12, `pip install -r requirements.txt`, `pytest` | `.github/workflows/ci.yml` | Hecho · verde en el PR |
| 21 Grafana | Servicio en el puerto 3000; fuente `http://prometheus:9090` y dashboard cargados por provisioning | `docker-compose.yml`, `docker/grafana/`, `docker/grafana_dashboard.json` | Hecho · **falta verlo en vivo** |
| 8.2 Prometheus en vivo | Lo hace la DE en su máquina y manda la captura al grupo | Captura de `localhost:9090` | **Pendiente** |

## 2. Pruebas

Instalación limpia con Python 3.12 y `pip install -r requirements.txt`: **52 pasan y 3 omitidos** (los 3 de integración con MLflow). Antes del PR eran 32 pasan y 3 omitidos: suman los 8 de `data.py`, los 9 de la API que no estaban en `main` y los 3 que eran `xfail`.

## 3. Decisiones técnicas

| Decisión | Motivo |
|---|---|
| Un solo PR con los ajustes del review y el Sprint 2 | Los dos tocan `api/main.py`; separados chocarían entre sí |
| Incluir el commit de los tests de Jean | Los `xfail` estrictos solo se pueden quitar junto con el paso 17.1. Por eso el PR #8 de Jean chocaba con este en `tests/test_api.py` (el mismo archivo, pero aquí sin `xfail`): había que fusionar uno de los dos. Se fusionó el #10 y el #8 se cerró |
| Dashboard de Grafana versionado y cargado por provisioning | Cumple de una vez el paso 24.4: un Grafana limpio (`docker compose down -v`) lo vuelve a cargar solo |
| La API arranca aunque `src.predict` falle al importarse | `/health` y `/docs` siguen funcionando y `/predict` responde 503 con un mensaje que dice qué revisar |

## 4. Pendientes y alertas para el Scrum Master

1. **Prometheus y Grafana en vivo** (8.2, 20.1, 21): levantar el compose, ver el target UP con la API corriendo y una predicción en el dashboard.
2. **Paso 18** (con el MLE): probar `/predict` con el `champion` real y MLflow encendido.
3. **PR #8 de Jean:** chocaba con este PR en `tests/test_api.py`. Su contenido quedó en `main` con el #10 y el #8 se cerró. *(Corregido el 2026-11-30: antes decía que se podía fusionar sin conflicto.)*

# MLOps Green Data

Segmentación de países según su consumo de energía, su energía renovable y su nivel de ingreso, utilizando una arquitectura MLOps compuesta por versionado de datos, clustering, entrenamiento y registro de modelos en MLflow, una API desarrollada con FastAPI, una interfaz de usuario en Streamlit y monitoreo mediante Prometheus y Grafana.

> **Aviso:** los datos de energía utilizados en este proyecto son **datos de laboratorio y no estadísticas oficiales**, tal como se indica en el repositorio ETL de origen.

---

# Objetivo del Proyecto

Desarrollar una solución MLOps capaz de clasificar países en segmentos energéticos a partir de:

- Consumo energético.
- Energía renovable.
- Nivel de ingreso.

La solución permite exponer predicciones mediante una API, consultarlas desde una interfaz web y monitorear su funcionamiento mediante herramientas de observabilidad.

---

# Requisitos

- Python 3.12
- Git
- Docker Desktop (para Prometheus y Grafana)
- 4 GB de RAM mínimo

---

# Instalación

```powershell
git clone https://github.com/IscoAmariles/MLOps.git
cd MLOps

python -m venv .venv
.\.venv\Scripts\Activate.ps1

# Linux / Mac
# source .venv/bin/activate

pip install -r requirements.txt
```

---

# Datos

| Campo | Valor |
|---------|---------|
| Archivo en este repositorio | `data/raw/gold_final.csv` |
| Registros | 20 países |
| Columnas | 12 |
| Repositorio de origen | AndreLopezRendon/Laboratorio-Apache-Airflow- |
| Commit origen | `684fba9` |
| Archivo fuente | `data/gold/gold_final.csv` (capa Gold) |

El proyecto utiliza una copia local del dataset Gold y no depende de:

- Apache Airflow
- PostgreSQL
- API World Bank

La carga y validación de datos se realiza mediante:

```python
src.data.load_data()
```

---

# Arquitectura

```text
Green Data ETL
       ↓
gold_final.csv
       ↓
Clustering (KMeans)
       ↓
Entrenamiento ML
       ↓
MLflow Model Registry
       ↓
Alias Champion
       ↓
FastAPI
       ├── Streamlit
       ├── Log CSV
       └── Prometheus
               ↓
            Grafana
```

## Flujo

1. El dataset Gold del ETL se copia a `data/raw/gold_final.csv`.
2. Se generan los segmentos mediante KMeans.
3. Se entrenan varios modelos supervisados.
4. El mejor modelo se registra en MLflow como `champion`.
5. FastAPI expone el endpoint `/predict`.
6. Streamlit consume la API.
7. La API registra predicciones en CSV.
8. Prometheus recoge métricas de la API.
9. Grafana visualiza las métricas.

---

# Modelo: MLflow y Entrenamiento

El modelo `champion` **no se versiona en Git**.

Los siguientes archivos están incluidos en `.gitignore`:

```text
mlflow.db
mlartifacts/
```

Cada desarrollador genera localmente el modelo.

El entrenamiento es determinista:

```python
RANDOM_STATE = 42
```

---

## Terminal 1 - Servidor MLflow

```powershell
mlflow server --host 127.0.0.1 --port 5000 --backend-store-uri sqlite:///mlflow.db --default-artifact-root ./mlartifacts
```

Acceso:

```text
http://127.0.0.1:5000
```

---

## Terminal 2 - Entrenar y registrar Champion

```powershell
$env:PYTHONUTF8 = "1"
python -m src.train
```

> **Windows:** `$env:PYTHONUTF8 = "1"` evita un `UnicodeEncodeError`. MLflow
> imprime un emoji al cerrar cada run y la consola de Windows (cp1252) no lo
> puede mostrar. En Linux/Mac no hace falta.

El proceso:

1. Entrena Logistic Regression.
2. Entrena Random Forest.
3. Entrena Gradient Boosting.
4. Evalúa utilizando F1 Macro.
5. Selecciona el mejor modelo.
6. Lo registra como:

```text
models:/green-data-segmentation@champion
```

Cada ejecución genera una nueva versión del modelo y mueve el alias `champion` a la versión más reciente seleccionada.

---

## Validación rápida

```powershell
python -m src.predict
```

Resultado esperado:

```text
EE. UU.    -> Segmento 0
Colombia   -> Segmento 1
Noruega    -> Segmento 2
```

---

## Clustering (Opcional)

```powershell
python -m src.clustering
```

Genera:

- Selección de K.
- Centroides en unidades originales.
- Distribución por segmento.
- Cruce con Environmental_Status.

Resultados almacenados en:

```text
reports/
```

---

# Segmentos de Negocio

## Segmento 0 - Grandes consumidores poco renovables

Países con alto consumo energético y baja participación de energía renovable.

Ejemplos:

- China
- Estados Unidos
- India
- Alemania
- Japón
- Brasil
- Canadá
- Francia

---

## Segmento 1 - Transición intermedia

Países con indicadores energéticos intermedios y oportunidades de mejora en sostenibilidad.

Ejemplos:

- Colombia
- México
- España
- Australia
- Argentina
- Chile
- Perú
- Egipto
- Sudáfrica

---

## Segmento 2 - Líderes renovables

Países con alta participación de energía renovable respecto a su consumo energético.

Ejemplos:

- Noruega
- Uruguay
- Kenia

---

# Cómo Ejecutar el Proyecto

## Terminal 1 - MLflow

```powershell
mlflow server --host 127.0.0.1 --port 5000 --backend-store-uri sqlite:///mlflow.db --default-artifact-root ./mlartifacts
```

---

## Terminal 2 - Entrenamiento

```powershell
$env:PYTHONUTF8 = "1"   # solo Windows; ver la nota de la sección de MLflow
python -m src.train
```

---

## Terminal 3 - API

```powershell
uvicorn api.main:app --port 8000
```

Documentación:

```text
http://localhost:8000/docs
```

---

## Terminal 4 - Streamlit

```powershell
python -m streamlit run app/streamlit_app.py
```

Abre en http://localhost:8501. Necesita la API encendida (Terminal 3).

---

## Terminal 5 - Observabilidad

```powershell
docker compose up -d
```

Prometheus:

```text
http://localhost:9090
```

Grafana:

```text
http://localhost:3000
```

Credenciales por defecto:

```text
Usuario: admin
Contraseña: admin
```

Grafana carga automáticamente:

- La fuente de datos Prometheus.
- El dashboard **Green Data - Predicciones** definido en:

```text
docker/grafana_dashboard.json
```

---

## Tests

```powershell
pytest
```

---

## Entorno ETL

Si tienes levantado el stack de Airflow del proyecto ETL, se recomienda apagarlo antes de ejecutar este proyecto:

```powershell
docker compose down
```

desde la carpeta:

```text
airflow/
```

---

# Decisiones del Sprint Planning 1

Las siguientes decisiones corresponden a las **propuestas definidas para el Sprint Planning 1** y permanecerán en este estado hasta que exista un acta formal de aprobación por parte del equipo.

| ID | Decisión | Propuesta |
|----|-----------|------------|
| D1 | Qué predice el modelo | Segmento de país generado mediante KMeans. `Environmental_Status` no es el target. |
| D2 | Contrato de `/predict` | Entrada: `energy_consumption` (> 0), `renewable_energy` (≥ 0 y ≤ consumo), `income_level` (4 niveles del World Bank). Salida: `segment_id`, `segment_name`. Inválido → HTTP 422. |
| D3 | Modelo y métrica | Modelo `green-data-segmentation`, alias `champion` y métrica principal F1 Macro. |
| D4 | Métricas Prometheus | `green_data_prediction_count_total` y `green_data_segment_predictions_total`. |
| D5 | Origen de los datos | Copia de `gold_final.csv` obtenida del commit `684fba9` del proyecto ETL. |
| D6 | Unidades de energía | Los datos provienen de un laboratorio académico. No existe una unidad documentada para `Energy_Consumption` ni `Renewable_Energy`. |

> Nota: `Low income` no aparece en los datos de entrenamiento. La API acepta este valor como el nivel ordinal más bajo, pero el modelo no lo ha observado durante el entrenamiento.

---

# Contrato de la API

## Endpoint

```http
POST /predict
```

### Entrada

```json
{
  "energy_consumption": 250,
  "renewable_energy": 35,
  "income_level": "Upper middle income"
}
```

### Respuesta

```json
{
  "segment_id": 1,
  "segment_name": "Transición intermedia"
}
```

### Validación

```text
energy_consumption > 0
renewable_energy >= 0
renewable_energy <= energy_consumption
```

Errores:

```text
HTTP 422
```

---

# Casos de Aceptación

## Casos válidos

| Caso | Segmento esperado |
|--------|--------|
| EE. UU. | Grandes consumidores poco renovables |
| Colombia | Transición intermedia |
| Noruega | Líderes renovables |

---

## Casos inválidos

| Caso | Resultado esperado |
|---------|---------|
| Energy Consumption = 0 | HTTP 422 |
| Renewable Energy > Energy Consumption | HTTP 422 |

---

# Registro de Predicciones

Las predicciones válidas deben registrarse en:

```text
data/monitoring/api_predictions_log.csv
```

Las entradas inválidas no deben generar registros.

---

# Observabilidad

## Prometheus

Métricas monitoreadas:

```text
green_data_prediction_count_total

green_data_segment_predictions_total
```

---

## Grafana

Dashboard:

```text
Green Data - Predicciones
```

Permite visualizar:

- Total de predicciones realizadas.
- Predicciones por segmento.
- Actividad reciente del sistema.

---

# Guion de Demo

1. Presentación del problema de negocio.
2. Explicación del origen de los datos.
3. Revisión del entrenamiento y MLflow.
4. Ejecución de una predicción para cada segmento.
5. Prueba de un caso inválido.
6. Revisión del log CSV.
7. Visualización de métricas en Prometheus.
8. Visualización del dashboard en Grafana.
9. Conclusiones y limitaciones del proyecto.

---

# Limitaciones

- Dataset limitado a 20 países.
- Datos de laboratorio utilizados únicamente con fines académicos.
- No existen unidades documentadas para las variables energéticas.
- No son estadísticas oficiales.
- El modelo predice segmentos energéticos y no Environmental_Status.
- El nivel `Low income` es aceptado por la API, aunque no aparece en los datos de entrenamiento.

---

# Estructura del Proyecto

```text
api/                API FastAPI
app/                Interfaz Streamlit

data/
├── raw/            Dataset Gold
└── monitoring/     Logs de predicción

docker/             Prometheus y Grafana

docs/               Documentación y planes

src/
├── config.py
├── data.py
├── features.py
├── train.py
├── predict.py
└── clustering.py

tests/              Pruebas automatizadas
```

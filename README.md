# MLOps Green Data

Segmentación de países según su consumo de energía, su energía renovable y su nivel de ingreso, utilizando una arquitectura MLOps compuesta por:

- Versionado de datos.
- Clustering y segmentación.
- Entrenamiento y registro de modelos en MLflow.
- API REST desarrollada con FastAPI.
- Interfaz web en Streamlit.
- Observabilidad mediante Prometheus y Grafana.

> **Aviso:** los datos utilizados provienen de un laboratorio académico y **no corresponden a estadísticas oficiales**.

---

# Objetivo del Proyecto

Desarrollar una solución MLOps capaz de clasificar países en segmentos energéticos a partir de:

- Consumo energético.
- Energía renovable.
- Nivel de ingreso.

La solución permite exponer las predicciones mediante una API, visualizarlas en una interfaz amigable y monitorear su comportamiento mediante herramientas de observabilidad.

---

# Requisitos

- Python 3.12
- Git
- Docker Desktop (Prometheus y Grafana)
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

# Arquitectura

```text
Green Data ETL
       ↓
gold_final.csv
       ↓
Clustering (KMeans)
       ↓
Segmentos de negocio
       ↓
Entrenamiento ML
       ↓
MLflow Model Registry
       ↓
Alias Champion
       ↓
FastAPI
       ↓
Streamlit
       ↓
Prometheus
       ↓
Grafana
```

---

# Datos

| Campo | Valor |
|---------|---------|
| Archivo en este repositorio | `data/raw/gold_final.csv` |
| Registros | 20 países |
| Columnas | 12 |
| Origen | Green Data ETL |
| Commit origen | `684fba9` |
| Archivo fuente | `data/gold/gold_final.csv` |

El proyecto utiliza una copia local del dataset Gold y no depende de:

- Apache Airflow
- PostgreSQL
- API World Bank

La carga y validación de datos se realiza mediante:

```python
src.data.load_data()
```

---

# Modelo: MLflow y Entrenamiento

El modelo Champion no se almacena en Git.

Archivos ignorados:

```text
mlflow.db
mlartifacts/
```

Cada desarrollador genera su propio modelo localmente.

El entrenamiento es determinista:

```python
RANDOM_STATE = 42
```

---

## Terminal 1 - MLflow

```powershell
mlflow server --host 127.0.0.1 --port 5000 --backend-store-uri sqlite:///mlflow.db --default-artifact-root ./mlartifacts
```

Acceso:

```text
http://127.0.0.1:5000
```

---

## Terminal 2 - Entrenamiento

```powershell
python -m src.train
```

El proceso:

1. Entrena Logistic Regression.
2. Entrena Random Forest.
3. Entrena Gradient Boosting.
4. Evalúa usando F1 Macro.
5. Selecciona el mejor modelo.
6. Lo registra como:

```text
models:/green-data-segmentation@champion
```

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
- Centroides.
- Distribución por segmento.
- Cruce con Environmental_Status.

Salida:

```text
reports/
```

---

# Segmentos de Negocio

## Segmento 0

### Grandes consumidores poco renovables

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

## Segmento 1

### Transición intermedia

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

## Segmento 2

### Líderes renovables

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

## Terminal 2 - Entrenar Champion

```powershell
python -m src.train
```

---

## Terminal 3 - API FastAPI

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
streamlit run app/streamlit_app.py
```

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

Usuario:

```text
admin
```

Contraseña:

```text
admin
```

---

# Decisiones de Negocio

| ID | Decisión | Resultado |
|----|-----------|------------|
| D1 | Predicción | Segmento energético |
| D2 | Validaciones | Consumo > 0 y Renovable ≤ Consumo |
| D3 | Modelo | green-data-segmentation |
| D4 | Monitoreo | Prometheus + Grafana |
| D5 | Datos | Copia local de Gold ETL |
| D6 | Unidades | No documentadas; datos de laboratorio |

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

### Validaciones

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

## Registro de Predicciones

Las predicciones válidas deben registrarse en:

```text
data/monitoring/api_predictions_log.csv
```

Las entradas inválidas no deben generar registros.

---

# Observabilidad

## Prometheus

Métricas:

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

- Total de predicciones.
- Predicciones por segmento.
- Actividad reciente del sistema.

---

# Limitaciones

- Dataset limitado a 20 países.
- Datos de laboratorio utilizados con fines académicos.
- No existen unidades documentadas para las variables energéticas.
- No son estadísticas oficiales.
- El modelo predice segmentos energéticos, no Environmental_Status.
- El nivel "Low income" es aceptado por la API, aunque no aparece en los datos de entrenamiento.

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

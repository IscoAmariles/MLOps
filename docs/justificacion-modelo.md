# Justificación del modelo · paso 24.3

**Proyecto:** MLOps Green Data · **Rol:** ML Engineer (JH) · **Fecha:** 2026-11-29  
**Modelo registrado:** `models:/green-data-segmentation@champion` → versión 1, Logistic Regression

Este documento explica qué se modeló, cómo se eligieron los segmentos y el modelo, y **qué no demuestra** el resultado. Para reproducirlo, sigue la sección *Modelo: MLflow y entrenamiento* del [README](../README.md): el entrenamiento es determinista (`RANDOM_STATE = 42`).

## 1. Qué hace el modelo

1. **KMeans** agrupa los 20 países del Gold del ETL en 3 segmentos. Esos segmentos son el target (decisión D1). `Environmental_Status` no es ni entrada ni target: solo sirve para comparar.
2. Un **clasificador** aprende a asignar un país nuevo a uno de esos segmentos a partir de las entradas del contrato D2 (`energy_consumption`, `renewable_energy`, `income_level`).
3. Se registra el `Pipeline` completo (variables derivadas, escalado y modelo), así que la API no repite ninguna transformación.

## 2. Selección de los segmentos (k y variables)

Variables probadas, todas estandarizadas: consumo de energía (lineal o con `log1p`), `Renewable_Share` y, opcionalmente, el ingreso como ordinal. Para cada variante se probó k = 2…5 con `KMeans(n_init=10, random_state=42)`.

**Restricción:** cada segmento necesita al menos 3 países, porque la validación cruzada estratificada de 3 folds lo exige.

| Variante | k = 2 | k = 3 | k = 4 | k = 5 |
|---|---|---|---|---|
| `log_sin_ingreso` | 0,600 · [16, 4] | **0,410 · [9, 8, 3]** ← elegido | 0,420 · [7, 7, 3, 3] | 0,440 · [7, 7, 3, 2, 1] ✗ |
| `log_con_ingreso` | 0,498 · [17, 3] | 0,398 · [9, 8, 3] | 0,403 · [9, 8, 2, 1] ✗ | 0,368 · [7, 7, 3, 2, 1] ✗ |
| `lineal_sin_ingreso` | 0,606 · [17, 3] | 0,649 · [16, 3, 1] ✗ | 0,421 · [10, 6, 3, 1] ✗ | 0,515 · [7, 6, 3, 3, 1] ✗ |
| `lineal_con_ingreso` | 0,425 · [17, 3] | 0,372 · [10, 9, 1] ✗ | 0,446 · [8, 8, 3, 1] ✗ | 0,483 · [8, 8, 2, 1, 1] ✗ |

Cada celda muestra el silhouette y el tamaño de los segmentos. ✗ = algún segmento con menos de 3 países. Fuente: [`reports/clustering_k_selection.csv`](../reports/clustering_k_selection.csv).

**Por qué `log_sin_ingreso` con k = 3:**

- **El `log1p` del consumo es necesario.** Sin él, China (3000) y EE. UU. (1200) dominan la distancia y quedan segmentos de 1 país: `lineal_sin_ingreso` con k = 3 tiene el silhouette más alto de la tabla (0,649), pero deja a China sola.
- **El ingreso no ayuda a segmentar.** Con k = 3 baja el silhouette (0,398 contra 0,410) y mezcla a China y EE. UU. con España y Chile.
- **k = 2 tiene más silhouette (0,600) pero dice poco:** separa 4 países renovables del resto (16), y el negocio pidió distinguir también a los grandes consumidores.
- **k = 4 gana solo 0,01 de silhouette:** saca del grupo intermedio a Chile, Perú y España (share renovable ≈ 0,34) en un cuarto segmento de 3 países. Con 20 filas esa diferencia es ruido, y el corte es difícil de explicar frente a "Transición intermedia".
- **k = 3 se elige por interpretabilidad:** coincide con la hipótesis del PO y el PO aprobó los nombres ([docs/03](03_Revision_1_Product_Owner.md)).

Los segmentos resultantes (ids ordenados por share renovable medio):

| id | Segmento | n | Consumo medio | Share renovable medio | Países |
|---|---|---|---|---|---|
| 0 | Grandes consumidores poco renovables | 8 | 1075 | 0,09 | Brasil, Canadá, China, Francia, Alemania, India, Japón, EE. UU. |
| 1 | Transición intermedia | 9 | 277 | 0,17 | Argentina, Australia, Chile, Colombia, Egipto, México, Perú, Sudáfrica, España |
| 2 | Líderes renovables | 3 | 95 | 0,79 | Kenia, Noruega, Uruguay |

Cruce con `Environmental_Status`, la regla del ETL: el segmento 2 es 100 % Green y el 0 no tiene ningún Green. El segmento 1 mezcla los tres estados (4 Critical, 3 Green, 2 Moderate), lo esperable en un grupo intermedio.

## 3. Selección del modelo

Tres clasificadores con el mismo preprocesamiento, evaluados con **validación cruzada estratificada de 3 folds** y **F1 macro** (decisión D3). Con 20 filas, un conjunto de prueba aparte tendría 4–6 países, así que no se separó. El elegido se reentrenó con los 20 países.

**Regla de desempate, fijada antes de entrenar:** mayor F1 medio → menor desviación → modelo más simple (LR < RF < GB).

| Modelo | F1 macro (media ± desv.) | Por fold |
|---|---|---|
| **Logistic Regression** | **0,962 ± 0,054** | 1,00 · 0,89 · 1,00 |
| Random Forest | 0,924 ± 0,054 | 0,89 · 0,89 · 1,00 |
| Gradient Boosting | 0,801 ± 0,206 | 0,89 · 0,52 · 1,00 |

Fuente: [`reports/model_comparison.csv`](../reports/model_comparison.csv).

**Ganó Logistic Regression** por F1 medio, sin necesidad de desempate. Tiene sentido: las fronteras entre segmentos de KMeans son hiperplanos en el espacio estandarizado (celdas de Voronoi). El clasificador recibe ese mismo espacio, así que un modelo lineal puede reproducirlas. Gradient Boosting es el más inestable: un fold cae a 0,52, probablemente por sobreajuste con unos 13 países de entrenamiento por fold.

## 4. Evidencia en MLflow

**Los 3 runs del experimento `green-data-segmentation`.** Solo el de `logistic_regression` tiene modelo registrado:

![Runs en MLflow](img/mlflow/01_runs.png)

**Comparación** de `f1_macro_mean`, `f1_macro_std` y el silhouette del clustering (igual en los 3 runs, porque comparten los segmentos):

![Comparación de los 3 modelos](img/mlflow/02_comparacion.png)

**Modelo registrado** con el alias `champion` en la versión 1:

![Modelo registrado](img/mlflow/03_modelo_registrado.png)

**Versión 1:** run de origen `logistic_regression`, alias `champion` y esquema de entrada igual al contrato D2:

![Versión champion](img/mlflow/04_champion_version.png)

**Integración (paso 18, 29 nov):** con MLflow y la API encendidos, `/predict` devuelve lo mismo que `python -m src.predict`:

- EE. UU. → 0, Colombia → 1, Noruega → 2.
- Los 20 países del Gold salen en su segmento de entrenamiento (20/20).
- Las entradas inválidas devuelven 422.

## 5. Límites

- **Solo 20 países, con datos de laboratorio.** El ETL avisa que no son estadísticas oficiales y no documenta unidades (D6). Cada fold de validación tiene unos 7 países, así que un solo país mal clasificado mueve el F1 en más de 0,1.
- **El F1 no demuestra generalización: hay circularidad.** Los segmentos los crea KMeans con las mismas variables que luego recibe el clasificador. El clasificador aprende a reproducir las fronteras de KMeans, que son una función de sus propias entradas, así que un F1 alto es esperable por construcción. El F1 dice que el clasificador **imita bien a KMeans**, no que los segmentos predigan algo del mundo real.
- **Los segmentos dependen de este dataset.** Con otros países o datos nuevos, KMeans podría formar grupos distintos. Habría que reentrenar, revisar los nombres con el PO y registrar una versión nueva.
- **`income_level` no influye en la predicción.** El contrato D2 lo pide y la API lo valida, pero la variante elegida no lo usa. `Low income` no aparece en los datos.
- **El esquema registrado declara las entradas numéricas como enteros (`long`)**, porque los 20 valores del Gold son enteros. La API no se ve afectada: carga el modelo con `mlflow.sklearn` y le pasa `float`. Quien use el modelo como `pyfunc` con valores decimales podría recibir un error de esquema. Una mejora para la próxima versión es convertir a `float` antes de `infer_signature`.

**En resumen:** el valor del proyecto está en el flujo MLOps reproducible (datos versionados, experimentos comparables, modelo registrado con alias, API monitoreada y CI), no en la capacidad predictiva del modelo.

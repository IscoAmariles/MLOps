import sys
from pathlib import Path

import requests
import streamlit as st

# `streamlit run app/streamlit_app.py` solo agrega app/ al path de Python.
# Se agrega la raíz del repo para poder importar src.config.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.config import SEGMENT_DESCRIPTIONS  # noqa: E402

# ---------------------------------------------------------------------
# Configuración
# ---------------------------------------------------------------------

API_URL = "http://127.0.0.1:8000/predict"

st.set_page_config(
    page_title="Green Data Segmentation",
    page_icon="🌎",
    layout="centered",
)

# ---------------------------------------------------------------------
# Encabezado
# ---------------------------------------------------------------------

st.title("🌎 Green Data Segmentation")

st.markdown(
    """
    Clasificación de países según su:

    - Consumo energético
    - Energía renovable
    - Nivel de ingreso

    utilizando el modelo de segmentación del proyecto MLOps Green Data.
    """
)

# ---------------------------------------------------------------------
# Formulario
# ---------------------------------------------------------------------

st.subheader("Datos de entrada")

energy_consumption = st.number_input(
    label="Energy Consumption",
    min_value=1.0,  # D2: debe ser mayor que cero
    value=100.0,
    step=1.0,
)

renewable_energy = st.number_input(
    label="Renewable Energy",
    min_value=0.0,
    value=10.0,
    step=1.0,
)

income_level = st.selectbox(
    "Income Level",
    [
        "Low income",
        "Lower middle income",
        "Upper middle income",
        "High income",
    ],
)

# ---------------------------------------------------------------------
# Consulta a la API
# ---------------------------------------------------------------------

if st.button("Consultar Segmento", type="primary"):

    payload = {
        "energy_consumption": energy_consumption,
        "renewable_energy": renewable_energy,
        "income_level": income_level,
    }

    try:
        response = requests.post(
            API_URL,
            json=payload,
            timeout=10,
        )

        if response.status_code == 200:

            result = response.json()

            segment_id = result.get("segment_id")

            segment_name = result.get(
                "segment_name",
                "Segmento no identificado",
            )

            description = SEGMENT_DESCRIPTIONS.get(
                segment_id,
                "Sin descripción disponible.",
            )

            st.success("✅ Predicción realizada correctamente")

            st.subheader("Resultado")

            st.metric(
                label="Segmento asignado",
                value=segment_name,
            )

            st.info(description)

        elif response.status_code == 422:

            st.error(
                "Los datos ingresados no cumplen las reglas del negocio."
            )

            st.markdown(
                """
                Verifique que:

                - Energy Consumption sea mayor que 0.
                - Renewable Energy sea mayor o igual a 0.
                - Renewable Energy no supere Energy Consumption.
                - Income Level tenga un valor válido.
                """
            )

        else:

            st.error(
                f"Error inesperado al consultar la API (HTTP {response.status_code})."
            )

    except requests.exceptions.ConnectionError:

        st.error(
            """
            No fue posible conectarse con la API.

            Verifique que FastAPI esté ejecutándose en:

            http://127.0.0.1:8000
            """
        )

    except requests.exceptions.Timeout:

        st.error(
            "La API tardó demasiado en responder."
        )

    except Exception as e:

        st.error(
            f"Error inesperado: {str(e)}"
        )

# ---------------------------------------------------------------------
# Aviso obligatorio del proyecto
# ---------------------------------------------------------------------

st.divider()

st.warning(
    """
    ⚠️ **Datos de laboratorio. No corresponden a estadísticas oficiales.**

    Las variables **Energy_Consumption** y **Renewable_Energy**
    no poseen una unidad documentada en el dataset de origen.

    Los resultados de esta aplicación tienen fines académicos
    y demostrativos dentro del proyecto MLOps Green Data.
    """
)

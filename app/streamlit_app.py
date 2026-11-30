import streamlit as st
import requests

API_URL = "http://127.0.0.1:8000/predict"

SEGMENT_DESCRIPTIONS = {
    0: {
        "name": "Grandes consumidores poco renovables",
        "description": "Países con alto consumo energético y baja participación de energías renovables."
    },
    1: {
        "name": "Transición intermedia",
        "description": "Países con características energéticas intermedias y oportunidades de mejora en sostenibilidad."
    },
    2: {
        "name": "Líderes renovables",
        "description": "Países con alta participación de energías renovables respecto a su consumo energético."
    }
}

st.title("🌎 Green Data Segmentation")

st.markdown(
    """
    Clasificación de países según consumo energético,
    energía renovable y nivel de ingreso.
    """
)

energy_consumption = st.number_input(
    "Energy Consumption",
    min_value=0.0,
    value=100.0
)

renewable_energy = st.number_input(
    "Renewable Energy",
    min_value=0.0,
    value=10.0
)

income_level = st.selectbox(
    "Income Level",
    [
        "Low income",
        "Lower middle income",
        "Upper middle income",
        "High income"
    ]
)

if st.button("Consultar Segmento"):

    payload = {
        "energy_consumption": energy_consumption,
        "renewable_energy": renewable_energy,
        "income_level": income_level
    }

    try:

        response = requests.post(
            API_URL,
            json=payload,
            timeout=10
        )

        if response.status_code == 200:

            result = response.json()

            segment_id = result["segment_id"]
            segment_name = result["segment_name"]

            description = SEGMENT_DESCRIPTIONS.get(
                segment_id,
                {}
            ).get(
                "description",
                "Sin descripción disponible."
            )

            st.success("Predicción realizada correctamente")

            st.subheader(segment_name)

            st.write(description)

        elif response.status_code == 422:

            st.error(
                "Los datos ingresados no cumplen las reglas del negocio."
            )

        else:

            st.error(
                f"Error inesperado: {response.status_code}"
            )

    except requests.exceptions.ConnectionError:

        st.error(
            "La API no está disponible. Verifique que FastAPI esté ejecutándose."
        )

    except Exception as e:

        st.error(str(e))

st.divider()

st.warning(
    """
    Datos de laboratorio. No corresponden a estadísticas oficiales.

    Las variables Energy_Consumption y Renewable_Energy no poseen
    una unidad documentada en el dataset de origen.
    """
)
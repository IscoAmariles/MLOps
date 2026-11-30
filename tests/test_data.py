"""Tests de src/data.py (paso 17.4, DE)."""

import pandas as pd
import pytest

from src import config
from src.data import load_data


def make_valid_df(rows: int = 3) -> pd.DataFrame:
    """DataFrame mínimo con las 12 columnas del Gold."""
    return pd.DataFrame(
        {
            "Country": [f"Country {i}" for i in range(rows)],
            "Country_Code": [f"C{i:02d}" for i in range(rows)],
            "Capital_City": ["Capital"] * rows,
            "Region": ["Region"] * rows,
            "Income_Level": ["High income"] * rows,
            "Longitude": [0.0] * rows,
            "Latitude": [0.0] * rows,
            "Energy_Consumption": [100.0 + i for i in range(rows)],
            "Renewable_Energy": [10.0] * rows,
            "Energy_per_Renewable_Unit": [9.0] * rows,
            "Renewable_Share": [0.1] * rows,
            "Environmental_Status": ["Moderate"] * rows,
        }
    )


def test_valid_file_loads(tmp_path):
    path = tmp_path / "gold.csv"
    make_valid_df().to_csv(path, index=False)
    df = load_data(path)
    assert df.shape == (3, 12)


def test_missing_file_raises(tmp_path):
    with pytest.raises(FileNotFoundError, match="No se encontró"):
        load_data(tmp_path / "no_existe.csv")


def test_missing_column_raises(tmp_path):
    path = tmp_path / "gold.csv"
    make_valid_df().drop(columns=["Renewable_Energy"]).to_csv(path, index=False)
    with pytest.raises(ValueError, match="Renewable_Energy"):
        load_data(path)


def test_empty_file_raises(tmp_path):
    path = tmp_path / "gold.csv"
    path.write_text("", encoding="utf-8")
    with pytest.raises(ValueError, match="vacío"):
        load_data(path)


def test_header_only_raises(tmp_path):
    path = tmp_path / "gold.csv"
    make_valid_df(0).to_csv(path, index=False)
    with pytest.raises(ValueError, match="vacío"):
        load_data(path)


def test_nulls_in_required_column_raise(tmp_path):
    path = tmp_path / "gold.csv"
    df = make_valid_df()
    df.loc[1, "Energy_Consumption"] = None
    df.to_csv(path, index=False)
    with pytest.raises(ValueError, match="nulos"):
        load_data(path)


def test_duplicated_country_code_raises(tmp_path):
    path = tmp_path / "gold.csv"
    df = make_valid_df()
    df.loc[2, "Country_Code"] = df.loc[0, "Country_Code"]
    df.to_csv(path, index=False)
    with pytest.raises(ValueError, match="único"):
        load_data(path)


@pytest.mark.skipif(
    not config.RAW_DATA_PATH.exists(), reason="Falta data/raw/gold_final.csv"
)
def test_real_snapshot_has_20_countries():
    df = load_data()
    assert df.shape == (20, 12)
    assert list(df.columns) == config.EXPECTED_COLUMNS

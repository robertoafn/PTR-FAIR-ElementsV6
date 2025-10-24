import numpy as np
import pandas as pd
import pandera.errors as pa_errors

from src.schema_pubchem_ptable import get_schema


def _make_row(**overrides):
    base = {
        "AtomicNumber": 1,
        "Symbol": "H",
        "ElementName": "Hydrogen",
        "AtomicMass_g_mol": 1.008,
        "ElectronConfiguration": "1s1",
        "Electronegativity_Pauling": 2.20,
        "AtomicRadius_pm": np.nan,
        "IonizationEnergy_eV": 13.598,
        "ElectronAffinity_eV": 0.754,
        "OxidationStates": "-1, +1",
        "StandardState": "Gas",
        "MeltingPoint_K": 14.01,
        "BoilingPoint_K": 20.28,
        "Density_g_cm3": 0.00008988,
        "GroupBlock": "Nonmetal",
        "YearDiscovered": "1766",
        "CPKHexColor": "FFFFFF",
    }
    base.update(overrides)
    return base


def test_schema_valid_minimal_dataframe():
    schema = get_schema()
    df = pd.DataFrame(
        [
            _make_row(),
            _make_row(
                AtomicNumber=2,
                Symbol="He",
                ElementName="Helium",
                StandardState="Gas",
                GroupBlock="Noble gas",
            ),
        ]
    )
    out = schema.validate(df, lazy=True)
    assert isinstance(out, pd.DataFrame)


def test_schema_detects_groupblock_mismatch():
    schema = get_schema()
    # Hydrogen incorrectly tagged as Noble gas
    df_bad = pd.DataFrame(
        [
            _make_row(GroupBlock="Noble gas"),
        ]
    )
    try:
        schema.validate(df_bad, lazy=True)
        assert False, "SchemaErrors not raised for mismatched GroupBlock"
    except (pa_errors.SchemaError, pa_errors.SchemaErrors):
        pass

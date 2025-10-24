import pandas as pd

from src.schema_pubchem_ptable import get_schema


def test_minimal_valid_rows():
    schema = get_schema()
    df = pd.DataFrame(
        [
            {
                "AtomicNumber": 1,
                "Symbol": "H",
                "ElementName": "Hydrogen",
                "AtomicMass_g_mol": 1.008,
                "ElectronConfiguration": "1s1",
                "Electronegativity_Pauling": 2.2,
                "AtomicRadius_pm": 120.0,
                "IonizationEnergy_eV": 13.598,
                "ElectronAffinity_eV": 0.754,
                "OxidationStates": "+1, -1",
                "StandardState": "Gas",
                "MeltingPoint_K": 13.81,
                "BoilingPoint_K": 20.28,
                "Density_g_cm3": 0.00008988,
                "GroupBlock": "Nonmetal",
                "YearDiscovered": "1766",
                "CPKHexColor": "FFFFFF",
            },
            {
                "AtomicNumber": 2,
                "Symbol": "He",
                "ElementName": "Helium",
                "AtomicMass_g_mol": 4.0026,
                "ElectronConfiguration": "1s2",
                "Electronegativity_Pauling": None,
                "AtomicRadius_pm": 140.0,
                "IonizationEnergy_eV": 24.587,
                "ElectronAffinity_eV": None,
                "OxidationStates": "0",
                "StandardState": "Gas",
                "MeltingPoint_K": 0.95,
                "BoilingPoint_K": 4.22,
                "Density_g_cm3": 0.0001785,
                "GroupBlock": "Noble gas",
                "YearDiscovered": "1868",
                "CPKHexColor": "D9FFFF",
            },
        ]
    )
    # Should not raise
    schema.validate(df)

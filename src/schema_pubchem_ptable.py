from __future__ import annotations

import pandas as pd
import pandera.pandas as pa

SYMBOL_RE = r"^[A-Z][a-z]{0,2}$"
HEX_RE = r"^[0-9A-Fa-f]{6}$"
STD_STATES = {"Solid", "Liquid", "Gas"}

# Official IUPAC element symbols (1..118)
ALLOWED_SYMBOLS = {
    "H",
    "He",
    "Li",
    "Be",
    "B",
    "C",
    "N",
    "O",
    "F",
    "Ne",
    "Na",
    "Mg",
    "Al",
    "Si",
    "P",
    "S",
    "Cl",
    "Ar",
    "K",
    "Ca",
    "Sc",
    "Ti",
    "V",
    "Cr",
    "Mn",
    "Fe",
    "Co",
    "Ni",
    "Cu",
    "Zn",
    "Ga",
    "Ge",
    "As",
    "Se",
    "Br",
    "Kr",
    "Rb",
    "Sr",
    "Y",
    "Zr",
    "Nb",
    "Mo",
    "Tc",
    "Ru",
    "Rh",
    "Pd",
    "Ag",
    "Cd",
    "In",
    "Sn",
    "Sb",
    "Te",
    "I",
    "Xe",
    "Cs",
    "Ba",
    "La",
    "Ce",
    "Pr",
    "Nd",
    "Pm",
    "Sm",
    "Eu",
    "Gd",
    "Tb",
    "Dy",
    "Ho",
    "Er",
    "Tm",
    "Yb",
    "Lu",
    "Hf",
    "Ta",
    "W",
    "Re",
    "Os",
    "Ir",
    "Pt",
    "Au",
    "Hg",
    "Tl",
    "Pb",
    "Bi",
    "Po",
    "At",
    "Rn",
    "Fr",
    "Ra",
    "Ac",
    "Th",
    "Pa",
    "U",
    "Np",
    "Pu",
    "Am",
    "Cm",
    "Bk",
    "Cf",
    "Es",
    "Fm",
    "Md",
    "No",
    "Lr",
    "Rf",
    "Db",
    "Sg",
    "Bh",
    "Hs",
    "Mt",
    "Ds",
    "Rg",
    "Cn",
    "Nh",
    "Fl",
    "Mc",
    "Lv",
    "Ts",
    "Og",
}

ALLOWED_GROUPBLOCK = {
    "Nonmetal",
    "Noble gas",
    "Alkali metal",
    "Alkaline earth metal",
    "Metalloid",
    "Halogen",
    "Transition metal",
    "Post-transition metal",
    "Lanthanide",
    "Actinide",
}


def get_schema() -> pa.DataFrameSchema:
    # Cross-column coherence: GroupBlock must match the Symbol's family
    group_to_symbols = {
        "Noble gas": {"He", "Ne", "Ar", "Kr", "Xe", "Rn", "Og"},
        "Halogen": {"F", "Cl", "Br", "I", "At", "Ts"},
        "Alkali metal": {"Li", "Na", "K", "Rb", "Cs", "Fr"},
        "Alkaline earth metal": {"Be", "Mg", "Ca", "Sr", "Ba", "Ra"},
        "Metalloid": {"B", "Si", "Ge", "As", "Sb", "Te", "Po"},
        "Nonmetal": {"H", "C", "N", "O", "P", "S", "Se"},
        "Post-transition metal": {"Al", "Ga", "In", "Sn", "Tl", "Pb", "Bi", "Nh", "Fl", "Mc", "Lv"},
        "Lanthanide": {
            "La",
            "Ce",
            "Pr",
            "Nd",
            "Pm",
            "Sm",
            "Eu",
            "Gd",
            "Tb",
            "Dy",
            "Ho",
            "Er",
            "Tm",
            "Yb",
            "Lu",
        },
        "Actinide": {
            "Ac",
            "Th",
            "Pa",
            "U",
            "Np",
            "Pu",
            "Am",
            "Cm",
            "Bk",
            "Cf",
            "Es",
            "Fm",
            "Md",
            "No",
            "Lr",
        },
        "Transition metal": {
            "Sc",
            "Ti",
            "V",
            "Cr",
            "Mn",
            "Fe",
            "Co",
            "Ni",
            "Cu",
            "Zn",
            "Y",
            "Zr",
            "Nb",
            "Mo",
            "Tc",
            "Ru",
            "Rh",
            "Pd",
            "Ag",
            "Cd",
            "Hf",
            "Ta",
            "W",
            "Re",
            "Os",
            "Ir",
            "Pt",
            "Au",
            "Hg",
            "Rf",
            "Db",
            "Sg",
            "Bh",
            "Hs",
            "Mt",
            "Ds",
            "Rg",
            "Cn",
        },
    }

    def _gb_consistency(df):
        if "GroupBlock" not in df.columns or "Symbol" not in df.columns:
            return True
        gb = df["GroupBlock"].astype("string")
        sym = df["Symbol"].astype("string")
        import numpy as np

        n = len(df)
        res = np.ones(n, dtype=bool)
        na_mask = gb.isna().to_numpy(dtype=bool)
        keys = list(group_to_symbols.keys())
        isin_keys = gb.isin(keys).to_numpy(dtype=bool)
        for grp, allowed in group_to_symbols.items():
            idx = (gb == grp).to_numpy(dtype=bool)
            if idx.any():
                grp_ok = sym.isin(allowed).to_numpy(dtype=bool)
                res[idx] = grp_ok[idx]
        unexpected = ~(na_mask | isin_keys)
        res[unexpected] = False
        return pd.Series(res, index=df.index)

    return pa.DataFrameSchema(
        {
            "AtomicNumber": pa.Column(
                pa.Int64,
                checks=[pa.Check.ge(1), pa.Check.le(118)],
                nullable=False,
                unique=True,
                coerce=True,
            ),
            "Symbol": pa.Column(
                pa.String,
                checks=[pa.Check.str_matches(SYMBOL_RE), pa.Check.isin(sorted(ALLOWED_SYMBOLS))],
                nullable=False,
            ),
            "ElementName": pa.Column(pa.String, nullable=True),
            "AtomicMass_g_mol": pa.Column(pa.Float64, checks=[pa.Check.gt(0)], nullable=True),
            "ElectronConfiguration": pa.Column(pa.String, nullable=True),
            "Electronegativity_Pauling": pa.Column(
                pa.Float64, checks=[pa.Check.ge(0)], nullable=True
            ),
            "AtomicRadius_pm": pa.Column(pa.Float64, checks=[pa.Check.ge(0)], nullable=True),
            "IonizationEnergy_eV": pa.Column(pa.Float64, checks=[pa.Check.ge(0)], nullable=True),
            # Electron affinity can be negative in some conventions; allow any float
            "ElectronAffinity_eV": pa.Column(pa.Float64, nullable=True),
            "OxidationStates": pa.Column(pa.String, nullable=True),
            "StandardState": pa.Column(
                pa.String, checks=[pa.Check.isin(list(STD_STATES))], nullable=True
            ),
            "MeltingPoint_K": pa.Column(pa.Float64, checks=[pa.Check.ge(0)], nullable=True),
            "BoilingPoint_K": pa.Column(pa.Float64, checks=[pa.Check.ge(0)], nullable=True),
            "Density_g_cm3": pa.Column(pa.Float64, checks=[pa.Check.ge(0)], nullable=True),
            "GroupBlock": pa.Column(
                pa.String, checks=[pa.Check.isin(sorted(ALLOWED_GROUPBLOCK))], nullable=True
            ),
            # Year can be "Ancient"; keep as string and don't check numeric
            "YearDiscovered": pa.Column(pa.String, nullable=True),
            "CPKHexColor": pa.Column(
                pa.String, checks=[pa.Check.str_matches(HEX_RE)], nullable=True
            ),
        },
        coerce=True,
        strict=True,
        name="PubChem Periodic Table (Normalized)",
        checks=[
            pa.Check(
                _gb_consistency,
                element_wise=False,
                error="GroupBlock no coherente con el símbolo IUPAC",
            )
        ],
    )

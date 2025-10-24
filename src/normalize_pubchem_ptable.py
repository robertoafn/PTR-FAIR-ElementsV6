from __future__ import annotations

import hashlib
import re
from pathlib import Path
from typing import Optional

import numpy as np
import pandas as pd
import typer

app = typer.Typer(add_completion=False, no_args_is_help=True)

# Canonical column names in normalized dataset
CANON_COLS = [
    "AtomicNumber",
    "Symbol",
    "ElementName",
    "AtomicMass_g_mol",
    "ElectronConfiguration",
    "Electronegativity_Pauling",
    "AtomicRadius_pm",
    "IonizationEnergy_eV",
    "ElectronAffinity_eV",
    "OxidationStates",
    "StandardState",
    "MeltingPoint_K",
    "BoilingPoint_K",
    "Density_g_cm3",
    "GroupBlock",
    "YearDiscovered",
    "CPKHexColor",
]

RAW_TO_CANON = {
    "AtomicNumber": "AtomicNumber",
    "Symbol": "Symbol",
    "Name": "ElementName",
    "AtomicMass": "AtomicMass_g_mol",
    "ElectronConfiguration": "ElectronConfiguration",
    "Electronegativity": "Electronegativity_Pauling",
    "AtomicRadius": "AtomicRadius_pm",
    "IonizationEnergy": "IonizationEnergy_eV",
    "ElectronAffinity": "ElectronAffinity_eV",
    "OxidationStates": "OxidationStates",
    "StandardState": "StandardState",
    "MeltingPoint": "MeltingPoint_K",
    "BoilingPoint": "BoilingPoint_K",
    "Density": "Density_g_cm3",
    "GroupBlock": "GroupBlock",
    "YearDiscovered": "YearDiscovered",
    "CPKHexColor": "CPKHexColor",
}

STD_STATE_VALUES = {"solid": "Solid", "liquid": "Liquid", "gas": "Gas"}
HEX_RE = re.compile(r"^[0-9A-Fa-f]{6}$")
SYMBOL_RE = re.compile(r"^[A-Z][a-z]{0,2}$")


def _safe_to_numeric(s: pd.Series) -> pd.Series:
    return pd.to_numeric(s, errors="coerce")


def _clean_hex(hex_str: Optional[str]) -> Optional[str]:
    if hex_str is None or (isinstance(hex_str, float) and np.isnan(hex_str)):
        return np.nan
    s = str(hex_str).strip()
    s = s.replace("#", "").replace("0x", "").replace("0X", "")
    s = s.upper()
    if HEX_RE.match(s):
        return s
    return np.nan


def _clean_symbol(sym: Optional[str]) -> Optional[str]:
    if sym is None or (isinstance(sym, float) and np.isnan(sym)):
        return np.nan
    s = str(sym).strip()
    # Preserve proper casing if already valid; else try to title-case first letter
    if SYMBOL_RE.match(s):
        return s
    if len(s) >= 1:
        s2 = s[0].upper() + s[1:].lower()
        return s2 if SYMBOL_RE.match(s2) else np.nan
    return np.nan


def _clean_state(state: Optional[str]) -> Optional[str]:
    if state is None or (isinstance(state, float) and np.isnan(state)):
        return np.nan
    s = str(state).strip().lower()
    return STD_STATE_VALUES.get(s, np.nan)


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def normalize(in_csv: Path, out_parquet: Path, out_csv: Optional[Path] = None) -> dict:
    """Normalize PubChem Periodic Table CSV to canonical schema.

    Returns a dict with summary info (rows, cols, sha256, out paths).
    """
    in_csv = Path(in_csv)
    out_parquet = Path(out_parquet)
    if out_csv is not None:
        out_csv = Path(out_csv)

    out_parquet.parent.mkdir(parents=True, exist_ok=True)
    if out_csv is not None:
        out_csv.parent.mkdir(parents=True, exist_ok=True)

    # Read with utf-8-sig to handle BOM if present
    df_raw = pd.read_csv(in_csv, encoding="utf-8-sig")

    # Rename to canonical where applicable
    intersect_cols = {k: v for k, v in RAW_TO_CANON.items() if k in df_raw.columns}
    df = df_raw.rename(columns=intersect_cols).copy()

    # Ensure all canonical columns exist
    for col in CANON_COLS:
        if col not in df.columns:
            df[col] = np.nan

    # Type and value cleaning
    df["AtomicNumber"] = _safe_to_numeric(df["AtomicNumber"]).astype("Int64")
    df["Symbol"] = df["Symbol"].map(_clean_symbol)
    df["ElementName"] = df["ElementName"].astype("string")

    df["AtomicMass_g_mol"] = _safe_to_numeric(df["AtomicMass_g_mol"]).astype("Float64")
    df["Electronegativity_Pauling"] = _safe_to_numeric(df["Electronegativity_Pauling"]).astype(
        "Float64"
    )
    df["AtomicRadius_pm"] = _safe_to_numeric(df["AtomicRadius_pm"]).astype("Float64")
    df["IonizationEnergy_eV"] = _safe_to_numeric(df["IonizationEnergy_eV"]).astype("Float64")
    df["ElectronAffinity_eV"] = _safe_to_numeric(df["ElectronAffinity_eV"]).astype("Float64")
    df["Density_g_cm3"] = _safe_to_numeric(df["Density_g_cm3"]).astype("Float64")

    df["MeltingPoint_K"] = _safe_to_numeric(df["MeltingPoint_K"]).astype("Float64")
    df["BoilingPoint_K"] = _safe_to_numeric(df["BoilingPoint_K"]).astype("Float64")

    df["ElectronConfiguration"] = df["ElectronConfiguration"].astype("string")
    df["OxidationStates"] = df["OxidationStates"].astype("string")
    df["StandardState"] = df["StandardState"].map(_clean_state).astype("string")
    df["GroupBlock"] = df["GroupBlock"].astype("string")

    # YearDiscovered may contain "Ancient"; keep as string
    df["YearDiscovered"] = df["YearDiscovered"].astype("string")

    # Clean hex color
    df["CPKHexColor"] = df["CPKHexColor"].map(_clean_hex).astype("string")

    # Reorder columns
    df = df[CANON_COLS]

    # Persist Parquet (interim)
    df.to_parquet(out_parquet, index=False)

    # Optionally write a normalized CSV for external consumption
    out_csv_path = None
    if out_csv is not None:
        df.to_csv(out_csv, index=False, encoding="utf-8")
        out_csv_path = str(out_csv)

    return {
        "rows": int(df.shape[0]),
        "cols": int(df.shape[1]),
        "source_csv": str(in_csv),
        "source_sha256": _sha256_file(in_csv),
        "out_parquet": str(out_parquet),
        "out_csv": out_csv_path,
    }


@app.command()
def main(
    in_csv: Path = typer.Option(
        Path("PubChemElements_all.csv"), help="Ruta al CSV crudo de PubChem"
    ),
    out_parquet: Path = typer.Option(
        Path("data/interim/pubchem_ptable_norm.parquet"), help="Salida Parquet normalizada"
    ),
    out_csv: Optional[Path] = typer.Option(
        None, help="Opcional: exportar CSV normalizado para consumo externo"
    ),
):
    summary = normalize(in_csv, out_parquet, out_csv)
    typer.echo(summary)


if __name__ == "__main__":
    app()

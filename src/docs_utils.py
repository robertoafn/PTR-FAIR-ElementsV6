from __future__ import annotations

from pathlib import Path
from typing import Dict, Tuple
import pandas as pd

# Optional plotting deps
try:
    import matplotlib

    matplotlib.use("Agg")  # headless backend
    import matplotlib.pyplot as plt
except Exception:  # pragma: no cover - plotting is optional
    matplotlib = None
    plt = None

# Column specs used for documentation generation
# name: (dtype, unit, description, normalization, validation_checks)
COLUMN_SPECS: Dict[str, Tuple[str, str, str, str, str]] = {
    "AtomicNumber": (
        "Int64",
        "",
        "Número atómico (PK)",
        "rename; to_int;",
        "in_range[1..118]; unique; not_null",
    ),
    "Symbol": (
        "string",
        "",
        "Símbolo IUPAC (SK)",
        "strip; case-normalize;",
        "regex ^[A-Z][a-z]{0,2}$; whitelist IUPAC; not_null",
    ),
    "ElementName": ("string", "", "Nombre del elemento", "rename;", ""),
    "AtomicMass_g_mol": (
        "Float64",
        "g/mol",
        "Masa atómica estándar",
        "rename; to_float;",
        "> 0 or NA",
    ),
    "ElectronConfiguration": ("string", "", "Configuración electrónica", "rename;", ""),
    "Electronegativity_Pauling": (
        "Float64",
        "Pauling",
        "Electronegatividad (Pauling)",
        "rename; to_float;",
        ">= 0 or NA",
    ),
    "AtomicRadius_pm": ("Float64", "pm", "Radio atómico (pm)", "rename; to_float;", ">= 0 or NA"),
    "IonizationEnergy_eV": (
        "Float64",
        "eV",
        "Energía de ionización (eV)",
        "rename; to_float;",
        ">= 0 or NA",
    ),
    "ElectronAffinity_eV": (
        "Float64",
        "eV",
        "Afinidad electrónica (eV)",
        "rename; to_float;",
        "float or NA",
    ),
    "OxidationStates": ("string", "", "Estados de oxidación reportados", "rename;", ""),
    "StandardState": (
        "string",
        "",
        "Estado estándar (S/L/G)",
        "rename; map to {Solid,Liquid,Gas};",
        "in {Solid,Liquid,Gas} or NA",
    ),
    "MeltingPoint_K": ("Float64", "K", "Punto de fusión (K)", "rename; to_float;", ">= 0 or NA"),
    "BoilingPoint_K": (
        "Float64",
        "K",
        "Punto de ebullición (K)",
        "rename; to_float;",
        ">= 0 or NA",
    ),
    "Density_g_cm3": ("Float64", "g/cm3", "Densidad (g/cm³)", "rename; to_float;", ">= 0 or NA"),
    "GroupBlock": ("string", "", "Bloque/grupo químico (categoría)", "rename;", "allowed set"),
    "YearDiscovered": (
        "string",
        "",
        "Año de descubrimiento (o 'Ancient')",
        "rename; keep string;",
        "",
    ),
    "CPKHexColor": (
        "string",
        "hex",
        "Color CPK (hex)",
        "rename; uppercase; strip '#';",
        "regex 6-hex or NA",
    ),
}


def write_data_dictionary(md_path: Path, columns: list[str]) -> None:
    md_path.parent.mkdir(parents=True, exist_ok=True)
    lines = ["# Diccionario de Datos — PTR v6\n"]
    lines.append("\n| Columna | Tipo | Unidad | Descripción | Normalización | Validación |")
    lines.append("|---|---|---|---|---|---|")
    for col in columns:
        dtype, unit, desc, norm, checks = COLUMN_SPECS.get(col, ("", "", "", "", ""))
        lines.append(f"| {col} | {dtype} | {unit} | {desc} | {norm} | {checks} |")
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_stats_report(md_path: Path, df: pd.DataFrame) -> None:
    md_path.parent.mkdir(parents=True, exist_ok=True)
    imgs_dir = md_path.parent / "img"
    imgs_dir.mkdir(parents=True, exist_ok=True)
    lines = ["# Estadísticas de Columnas — PTR v6\n"]
    for col in df.columns:
        s = df[col]
        lines.append(f"\n## {col}")
        lines.append(f"- dtype: {s.dtype}")
        lines.append(f"- count: {int(s.count())}")
        lines.append(f"- nulls: {int(s.isna().sum())}")
        lines.append(f"- distinct: {int(s.nunique(dropna=True))}")
        if pd.api.types.is_numeric_dtype(s):
            desc = s.describe(percentiles=[0.25, 0.5, 0.75])
            for k in ["min", "25%", "50%", "75%", "max", "mean", "std"]:
                if k in desc:
                    lines.append(f"- {k}: {desc[k]}")

            # Plot histogram for numeric columns if matplotlib is available
            if plt is not None:
                try:
                    fig = plt.figure(figsize=(5, 3))
                    s.dropna().plot(kind="hist", bins=30, color="#4C78A8", edgecolor="white")
                    plt.title(f"Histograma — {col}")
                    plt.xlabel(col)
                    plt.tight_layout()
                    img_path = imgs_dir / f"{col}.png"
                    fig.savefig(img_path, dpi=120)
                    plt.close(fig)
                    # Embed image link
                    rel_img_path = Path("img") / f"{col}.png"
                    lines.append(f"\n![Histograma — {col}]({rel_img_path.as_posix()})\n")
                except Exception:
                    # If plotting fails, continue without image
                    pass
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_nulls_audit(md_path: Path, df: pd.DataFrame) -> None:
    """Write a focused audit of missingness per column, sorted by % nulls desc.

    Includes: dtype, non-null count, null count, null %, distinct count.
    Adds a short interpretation note based on null % thresholds.
    """
    md_path.parent.mkdir(parents=True, exist_ok=True)
    rows = []
    n = int(df.shape[0]) if df.shape[0] else 1
    for col in df.columns:
        s = df[col]
        nulls = int(s.isna().sum())
        non_null = int(s.notna().sum())
        null_pct = (nulls / n) * 100.0
        distinct = int(s.nunique(dropna=True))
        dtype = str(s.dtype)
        if null_pct >= 40:
            note = "ALTA AUSENCIA (esperable en fuentes públicas para ciertas propiedades); no imputar"
        elif null_pct >= 10:
            note = "AUSENCIA MODERADA; documentada como NA; evaluar fuentes alternativas si es crítico"
        else:
            note = "BAJA AUSENCIA; cobertura adecuada"
        rows.append(
            {
                "col": col,
                "dtype": dtype,
                "non_null": non_null,
                "nulls": nulls,
                "null_pct": null_pct,
                "distinct": distinct,
                "note": note,
            }
        )

    audit = (
        pd.DataFrame(rows)
        .sort_values(["null_pct", "col"], ascending=[False, True])
        .reset_index(drop=True)
    )

    lines = ["# Auditoría de Nulos — PTR v6\n"]
    lines.append(f"Total de filas: {n}\n")
    lines.append("| Columna | dtype | non-null | nulls | %nulls | distinct | nota |")
    lines.append("|---|---|---:|---:|---:|---:|---|")
    for _, r in audit.iterrows():
        lines.append(
            f"| {r['col']} | {r['dtype']} | {int(r['non_null'])} | {int(r['nulls'])} | {r['null_pct']:.1f}% | {int(r['distinct'])} | {r['note']} |"
        )

    # Top 5 con mayor % de nulos en bullets
    lines.append("\n## Top 5 columnas con mayor % de nulos")
    top5 = audit.head(5)
    for _, r in top5.iterrows():
        lines.append(
            f"- {r['col']}: {r['nulls']} nulos ({r['null_pct']:.1f}%) — {r['note']}"
        )

    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

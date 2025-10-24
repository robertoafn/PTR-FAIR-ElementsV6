from __future__ import annotations

import datetime as dt
import hashlib
import shutil
from pathlib import Path
from typing import Dict, List, Tuple, Optional

import pandas as pd
import pandera.errors as pa_errors
import typer

from .schema_pubchem_ptable import get_schema
from .config import (
    DATASET_BASE_NAME,
    DATASET_VERSION,
    SCHEMA_VERSION,
    T_AMBIENT_K,
    DENSITY_THRESHOLDS,
    SUBLIMATION_SYMBOLS,
)

app = typer.Typer(add_completion=False, no_args_is_help=True)


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def _dataset_metrics(df: pd.DataFrame) -> Dict[str, int]:
    return {
        "rows": int(df.shape[0]),
        "cols": int(df.shape[1]),
        "dup_AtomicNumber": int(df["AtomicNumber"].duplicated().sum()),
        "null_AtomicNumber": int(df["AtomicNumber"].isna().sum()),
    }


def _validation_summary(schema_errors: pa_errors.SchemaErrors | None) -> Tuple[bool, pd.DataFrame]:
    if schema_errors is None:
        # PASS, empty summary
        return True, pd.DataFrame(columns=["column", "check", "n_failures"])
    fc = schema_errors.failure_cases.copy()
    # Aggregate by column + check
    if fc.empty:
        return False, pd.DataFrame(columns=["column", "check", "n_failures"])
    agg = (
        fc.groupby(["column", "check"])
        .size()
        .reset_index(name="n_failures")
        .sort_values(["n_failures", "column"], ascending=[False, True])
    )
    return False, agg


def _write_qa_report(
    out_md: Path,
    status: str,
    metrics: Dict[str, int],
    val_summary: pd.DataFrame,
    out_csv_path: Path | None,
    out_parquet_path: Path,
    out_sha: str | None,
    df: pd.DataFrame,
    dataset_full_name: str,
    dataset_version: str,
    schema_version: str,
):
    out_md.parent.mkdir(parents=True, exist_ok=True)
    lines: List[str] = []
    lines.append("# Reporte de Validación (Pandera)\n")
    lines.append(f"\nEstado: {status}\n")
    lines.append(f"\nDataset: {dataset_full_name}")
    lines.append(f"\nVersión dataset: {dataset_version}")
    lines.append(f"\nVersión esquema: {schema_version}")
    lines.append("\nResumen:")
    lines.append(f"- Filas: {metrics['rows']}")
    lines.append(f"- Columnas: {metrics['cols']}")
    lines.append(f"- Duplicados en AtomicNumber: {metrics['dup_AtomicNumber']}")
    lines.append(f"- Nulos en AtomicNumber: {metrics['null_AtomicNumber']}")

    # Detalles (primeras 20 filas de fallos por brevedad)
    lines.append("\nDetalles:")
    if val_summary is not None and not val_summary.empty:
        head = val_summary.head(20)
        for _, r in head.iterrows():
            lines.append(f"- {r['column']}: {r['check']} → {int(r['n_failures'])} fallos")
        if len(val_summary) > 20:
            lines.append(f"- ... y {len(val_summary) - 20} filas adicionales")
    else:
        lines.append("- Sin fallos registrados por el esquema")

    lines.append("\nArtefactos:")
    if out_csv_path is not None:
        lines.append(f"- {out_csv_path.name}")
    lines.append(f"- {out_parquet_path.name}")
    if out_sha is not None:
        lines.append(f"- SHA256 (CSV fuente): {out_sha}")

    lines.append("\nObservaciones y acciones correctivas:")
    lines.append("- ")

    # Soft scientific check: StandardState vs ambient T coherence (informational)
    try:
        T = float(T_AMBIENT_K)
        ss = df["StandardState"].astype("string")
        mp = df["MeltingPoint_K"]
        bp = df["BoilingPoint_K"]
        sym = df["Symbol"].astype("string")
        name = df["ElementName"].astype("string")

        issues_rows = []
        # Gas should have bp <= T when bp is known
        gas_known = ss.eq("Gas") & bp.notna()
        gas_bad = gas_known & (bp > T)
        # Liquid should have mp < T < bp when both known
        liq_known = ss.eq("Liquid") & mp.notna() & bp.notna()
        liq_bad = liq_known & ((mp >= T) | (bp <= T))
        # Solid should have mp > T when mp known
        sol_known = ss.eq("Solid") & mp.notna()
        sol_bad = sol_known & (mp <= T)

        for idx in df.index[gas_bad]:
            issues_rows.append(
                {
                    "Symbol": str(sym.loc[idx]),
                    "ElementName": str(name.loc[idx]),
                    "StandardState": str(ss.loc[idx]),
                    "MeltingPoint_K": mp.loc[idx],
                    "BoilingPoint_K": bp.loc[idx],
                    "rule": f"Gas expects BoilingPoint_K <= {T}K",
                }
            )
        for idx in df.index[liq_bad]:
            issues_rows.append(
                {
                    "Symbol": str(sym.loc[idx]),
                    "ElementName": str(name.loc[idx]),
                    "StandardState": str(ss.loc[idx]),
                    "MeltingPoint_K": mp.loc[idx],
                    "BoilingPoint_K": bp.loc[idx],
                    "rule": f"Liquid expects MeltingPoint_K < {T}K < BoilingPoint_K",
                }
            )
        for idx in df.index[sol_bad]:
            issues_rows.append(
                {
                    "Symbol": str(sym.loc[idx]),
                    "ElementName": str(name.loc[idx]),
                    "StandardState": str(ss.loc[idx]),
                    "MeltingPoint_K": mp.loc[idx],
                    "BoilingPoint_K": bp.loc[idx],
                    "rule": f"Solid expects MeltingPoint_K > {T}K",
                }
            )

        lines.append(f"\nChequeo científico (informativo): StandardState vs T={T} K")
        if issues_rows:
            lines.append(f"- Posibles incoherencias: {len(issues_rows)}")
            # show first 10
            for r in issues_rows[:10]:
                lines.append(
                    "- {Symbol} ({ElementName}): state={StandardState}, Mp={MeltingPoint_K}, Bp={BoilingPoint_K} → {rule}".format(
                        **r
                    )
                )
            if len(issues_rows) > 10:
                lines.append(f"- ... y {len(issues_rows) - 10} adicionales")
        else:
            lines.append("- Sin incoherencias detectadas con datos disponibles")
    except Exception:
        # Never fail QA generation due to this optional section
        lines.append("\nChequeo científico (informativo): no disponible por error interno")

    # Additional soft physical rules (informational only)
    try:
        lines.append("\nReglas físicas adicionales (informativo)")
        # 1) MeltingPoint_K < BoilingPoint_K when both present (excluding sublimation symbols)
        mp = df["MeltingPoint_K"]
        bp = df["BoilingPoint_K"]
        sym = df["Symbol"].astype("string")
        name = df["ElementName"].astype("string")
        have_both = mp.notna() & bp.notna()
        order_bad = have_both & (bp <= mp) & (~sym.isin(list(SUBLIMATION_SYMBOLS)))
        bad_idx = list(df.index[order_bad])
        if bad_idx:
            lines.append(f"- Orden térmico Mp<Bp: {len(bad_idx)} potenciales inconsistencias")
            for idx in bad_idx[:10]:
                lines.append(
                    f"  - {sym.loc[idx]} ({name.loc[idx]}): Mp={mp.loc[idx]}, Bp={bp.loc[idx]}"
                )
            if len(bad_idx) > 10:
                lines.append(f"  - ... y {len(bad_idx) - 10} adicionales")
        else:
            lines.append("- Orden térmico Mp<Bp: sin problemas detectados cuando ambos existen")

        # 2) Density vs StandardState heuristics at ~ambient (very rough)
        dens = df["Density_g_cm3"]
        ss = df["StandardState"].astype("string")
        # thresholds (heuristic) from config
        gas_max = float(DENSITY_THRESHOLDS.get("Gas", {}).get("max", 0.05))
        liq_min = float(DENSITY_THRESHOLDS.get("Liquid", {}).get("min", 0.2))
        sol_min = float(DENSITY_THRESHOLDS.get("Solid", {}).get("min", 0.3))
        gas_bad = ss.eq("Gas") & dens.notna() & (dens > gas_max)
        liq_bad = ss.eq("Liquid") & dens.notna() & (dens < liq_min)
        sol_bad = ss.eq("Solid") & dens.notna() & (dens < sol_min)
        total_bad = int(gas_bad.sum() + liq_bad.sum() + sol_bad.sum())
        if total_bad:
            lines.append(f"- Densidad vs estado: {total_bad} posibles outliers (umbral heurístico)")
            for idx in list(df.index[gas_bad])[:5]:
                lines.append(
                    f"  - {sym.loc[idx]} ({name.loc[idx]}): estado=Gas, dens={dens.loc[idx]} (> {gas_max})"
                )
            for idx in list(df.index[liq_bad])[:5]:
                lines.append(
                    f"  - {sym.loc[idx]} ({name.loc[idx]}): estado=Liquid, dens={dens.loc[idx]} (< {liq_min})"
                )
            for idx in list(df.index[sol_bad])[:5]:
                lines.append(
                    f"  - {sym.loc[idx]} ({name.loc[idx]}): estado=Solid, dens={dens.loc[idx]} (< {sol_min})"
                )
        else:
            lines.append("- Densidad vs estado: sin outliers según umbrales heurísticos")
    except Exception:
        lines.append("\nReglas físicas adicionales (informativo): no disponible por error interno")

    # Column-wise summary
    lines.append("\nResumen por columna:")
    for col in df.columns:
        s = df[col]
        nulls = int(s.isna().sum())
        distinct = int(s.nunique(dropna=True))
        dtype = str(s.dtype)
        msg = f"- {col}: dtype={dtype}; nulls={nulls}; distinct={distinct}"
        if pd.api.types.is_numeric_dtype(s):
            cmin = s.min(skipna=True)
            cmax = s.max(skipna=True)
            if pd.notna(cmin) and pd.notna(cmax):
                msg += f"; min={cmin}; max={cmax}"
        lines.append(msg)

    out_md.write_text("\n".join(lines), encoding="utf-8")


def _archive_old_versions(processed_dir: Path, base_name: str, current_version: str) -> int:
    """Move old versioned artifacts to processed/archive/.

    Any file starting with base_name and not containing current_version will be moved.
    Returns number of files moved.
    """
    processed_dir.mkdir(parents=True, exist_ok=True)
    archive_dir = processed_dir / "archive"
    archive_dir.mkdir(parents=True, exist_ok=True)
    moved = 0
    for p in processed_dir.iterdir():
        if not p.is_file():
            continue
        name = p.name
        if name.startswith(base_name) and (current_version not in name):
            shutil.move(str(p), str(archive_dir / name))
            moved += 1
    return moved


def _make_datacard(
    df: pd.DataFrame,
    overall_pass: bool,
    val_summary: pd.DataFrame,
    source_csv: Path,
    source_sha: str,
    dataset_full_name: str,
    dataset_version: str,
) -> pd.DataFrame:
    # dataset-level rows
    now_utc = dt.datetime.utcnow().replace(microsecond=0).isoformat() + "Z"
    rows = [
        {
            "scope": "dataset",
            "name": "dataset_name",
            "value": dataset_full_name,
            "type": "",
            "unit": "",
            "source": str(source_csv.name),
            "normalization": "PubChem CSV → columnas canónicas, tipos y limpieza básica",
            "validation_checks": f"Pandera schema v{SCHEMA_VERSION}",
            "validation_result": "PASS" if overall_pass else "FAIL",
            "notes": "",
        },
        {
            "scope": "dataset",
            "name": "dataset_version",
            "value": dataset_version,
            "type": "string",
            "unit": "",
            "source": "",
            "normalization": "",
            "validation_checks": "",
            "validation_result": "",
            "notes": "",
        },
        {
            "scope": "dataset",
            "name": "schema_version",
            "value": SCHEMA_VERSION,
            "type": "string",
            "unit": "",
            "source": "",
            "normalization": "",
            "validation_checks": "",
            "validation_result": "",
            "notes": "",
        },
        {
            "scope": "dataset",
            "name": "row_count",
            "value": str(df.shape[0]),
            "type": "int",
            "unit": "",
            "source": str(source_csv.name),
            "normalization": "",
            "validation_checks": "PK AtomicNumber único",
            "validation_result": "PASS" if overall_pass else "FAIL",
            "notes": "",
        },
        {
            "scope": "dataset",
            "name": "column_count",
            "value": str(df.shape[1]),
            "type": "int",
            "unit": "",
            "source": str(source_csv.name),
            "normalization": "",
            "validation_checks": "",
            "validation_result": "",
            "notes": "",
        },
        {
            "scope": "dataset",
            "name": "primary_key",
            "value": "AtomicNumber",
            "type": "int",
            "unit": "",
            "source": "",
            "normalization": "",
            "validation_checks": "unique & 1..118",
            "validation_result": "PASS" if overall_pass else "FAIL",
            "notes": "",
        },
        {
            "scope": "dataset",
            "name": "secondary_key",
            "value": "Symbol",
            "type": "string",
            "unit": "",
            "source": "",
            "normalization": "case-normalized (Aa)",
            "validation_checks": "regex ^[A-Z][a-z]{0,2}$",
            "validation_result": "PASS" if overall_pass else "FAIL",
            "notes": "",
        },
        {
            "scope": "dataset",
            "name": "source_sha256",
            "value": source_sha,
            "type": "sha256",
            "unit": "",
            "source": str(source_csv.name),
            "normalization": "",
            "validation_checks": "",
            "validation_result": "",
            "notes": "",
        },
        {
            "scope": "dataset",
            "name": "ingest_utc",
            "value": now_utc,
            "type": "datetime",
            "unit": "UTC",
            "source": "",
            "normalization": "",
            "validation_checks": "",
            "validation_result": "",
            "notes": "",
        },
    ]

    # Build a quick lookup for failures per column
    fail_map: Dict[str, int] = {}
    if val_summary is not None and not val_summary.empty:
        col_counts = val_summary.groupby("column")["n_failures"].sum().to_dict()
        fail_map = {str(k): int(v) for k, v in col_counts.items()}

    # Define column-level specs
    specs = {
        "AtomicNumber": ("Int64", "", "rename; to_int;", "in_range[1..118]; unique; not_null"),
        "Symbol": ("string", "", "strip; case-normalize;", "regex ^[A-Z][a-z]{0,2}$; not_null"),
        "ElementName": ("string", "", "rename;", ""),
        "AtomicMass_g_mol": ("Float64", "g/mol", "rename; to_float;", "> 0 or NA"),
        "ElectronConfiguration": ("string", "", "rename;", ""),
        "Electronegativity_Pauling": ("Float64", "Pauling", "rename; to_float;", ">= 0 or NA"),
        "AtomicRadius_pm": ("Float64", "pm", "rename; to_float;", ">= 0 or NA"),
        "IonizationEnergy_eV": ("Float64", "eV", "rename; to_float;", ">= 0 or NA"),
        "ElectronAffinity_eV": ("Float64", "eV", "rename; to_float;", "float or NA"),
        "OxidationStates": ("string", "", "rename;", ""),
        "StandardState": (
            "string",
            "",
            "rename; map to {Solid,Liquid,Gas};",
            "in {Solid,Liquid,Gas} or NA",
        ),
        "MeltingPoint_K": ("Float64", "K", "rename; to_float;", ">= 0 or NA"),
        "BoilingPoint_K": ("Float64", "K", "rename; to_float;", ">= 0 or NA"),
        "Density_g_cm3": ("Float64", "g/cm3", "rename; to_float;", ">= 0 or NA"),
        "GroupBlock": ("string", "", "rename;", ""),
        "YearDiscovered": ("string", "", "rename; keep string (Ancient ok);", ""),
        "CPKHexColor": ("string", "hex", "rename; uppercase; strip '#';", "regex 6-hex or NA"),
    }

    for col, (dtype, unit, norm, checks) in specs.items():
        # Column summaries
        nulls = int(df[col].isna().sum())
        distinct = int(df[col].nunique(dropna=True))
        summary_bits = [
            f"violations={fail_map.get(col, 0)}",
            f"nulls={nulls}",
            f"distinct={distinct}",
        ]
        # Numeric min/max when applicable
        if pd.api.types.is_numeric_dtype(df[col]):
            try:
                cmin = df[col].min(skipna=True)
                cmax = df[col].max(skipna=True)
                if pd.notna(cmin) and pd.notna(cmax):
                    summary_bits.append(f"min={cmin}")
                    summary_bits.append(f"max={cmax}")
            except Exception:
                pass
        rows.append(
            {
                "scope": "column",
                "name": col,
                "value": "",
                "type": dtype,
                "unit": unit,
                "source": col,
                "normalization": norm,
                "validation_checks": checks,
                "validation_result": "PASS" if fail_map.get(col, 0) == 0 else "FAIL",
                "notes": "; ".join(summary_bits),
            }
        )

    card = pd.DataFrame(
        rows,
        columns=[
            "scope",
            "name",
            "value",
            "type",
            "unit",
            "source",
            "normalization",
            "validation_checks",
            "validation_result",
            "notes",
        ],
    )
    return card


def validate(
    in_parquet: Path,
    out_dir: Path,
    source_csv: Path,
    write_csv: bool = True,
    dataset_version: Optional[str] = None,
) -> dict:
    schema = get_schema()
    df = pd.read_parquet(in_parquet)

    metrics = _dataset_metrics(df)

    schema_errors = None
    try:
        # lazy=True to collect all failures
        schema.validate(df, lazy=True)
    except pa_errors.SchemaErrors as err:
        schema_errors = err

    overall_pass, val_summary = _validation_summary(schema_errors)

    out_dir.mkdir(parents=True, exist_ok=True)

    dv = dataset_version or DATASET_VERSION
    dataset_full_name = f"{DATASET_BASE_NAME}{dv}"
    out_parquet_path = out_dir / f"{dataset_full_name}.parquet"
    out_csv_path = out_dir / f"{dataset_full_name}.csv" if write_csv else None
    datacard_path = out_dir / f"{dataset_full_name}__DATACARD.csv"

    # Archive old versions before writing new artifacts
    _archive_old_versions(out_dir, DATASET_BASE_NAME, dv)

    # Only write processed if PASS
    if overall_pass:
        df.to_parquet(out_parquet_path, index=False)
        if out_csv_path is not None:
            df.to_csv(out_csv_path, index=False, encoding="utf-8")

    source_sha = _sha256_file(source_csv) if source_csv.exists() else None

    # QA report
    qa_md = Path("docs/QA/report_data_validation.md")
    _write_qa_report(
        qa_md,
        status="PASS" if overall_pass else "FAIL",
        metrics=metrics,
        val_summary=val_summary,
        out_csv_path=out_csv_path,
        out_parquet_path=out_parquet_path,
        out_sha=source_sha,
        df=df,
        dataset_full_name=dataset_full_name,
        dataset_version=dv,
        schema_version=SCHEMA_VERSION,
    )

    # Data card (always write, to make failures explicit)
    datacard = _make_datacard(
        df,
        overall_pass,
        val_summary,
        source_csv,
        source_sha or "",
        dataset_full_name,
        dv,
    )
    datacard.to_csv(datacard_path, index=False, encoding="utf-8")

    return {
        "pass": overall_pass,
        "rows": metrics["rows"],
        "cols": metrics["cols"],
        "out_parquet": str(out_parquet_path),
        "out_csv": str(out_csv_path) if out_csv_path is not None else None,
        "datacard_csv": str(datacard_path),
        "qa_report_md": str(qa_md),
    }


@app.command()
def main(
    in_parquet: Path = typer.Option(
        Path("data/interim/pubchem_ptable_norm.parquet"), help="Parquet normalizado"
    ),
    out_dir: Path = typer.Option(Path("data/processed"), help="Directorio de salidas validadas"),
    source_csv: Path = typer.Option(Path("PubChemElements_all.csv"), help="CSV fuente para SHA256"),
    no_csv: bool = typer.Option(False, help="No escribir CSV final (solo Parquet/Datacard/QA)"),
    dataset_version: Optional[str] = typer.Option(None, help="Override de versión del dataset (p.ej. v6_1)"),
):
    result = validate(
        in_parquet,
        out_dir,
        source_csv,
        write_csv=(not no_csv),
        dataset_version=dataset_version,
    )
    typer.echo(result)


if __name__ == "__main__":
    app()

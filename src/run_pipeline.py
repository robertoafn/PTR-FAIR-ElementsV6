from __future__ import annotations

from pathlib import Path
from typing import Optional
import typer
import pandas as pd

from .normalize_pubchem_ptable import normalize, CANON_COLS
from .validate_pubchem_ptable import validate
from .fair_utils import write_ingest_fair
from .docs_utils import write_data_dictionary, write_stats_report, write_nulls_audit

app = typer.Typer(add_completion=False, no_args_is_help=True)


@app.command()
def main(
    source_csv: Path = typer.Option(Path("PubChemElements_all.csv"), help="CSV crudo de PubChem"),
    interim_parquet: Path = typer.Option(
        Path("data/interim/pubchem_ptable_norm.parquet"), help="Salida Parquet normalizada"
    ),
    interim_csv: Path = typer.Option(
        Path("data/interim/pubchem_ptable_norm.csv"), help="CSV normalizado (interim)"
    ),
    processed_dir: Path = typer.Option(
        Path("data/processed"), help="Directorio de salidas validadas"
    ),
    dataset_version: Optional[str] = typer.Option(
        None, help="Override de versión del dataset para artefactos (p.ej. v6_1)"
    ),
):
    norm = normalize(source_csv, interim_parquet, interim_csv)

    # Auto-update FAIR ingest document based on normalization output
    fair_md = Path("docs/FAIR/ingest_pubchem_ptable.md")
    write_ingest_fair(
        target_md=fair_md,
        source_url="https://pubchem.ncbi.nlm.nih.gov/rest/pug/periodictable/CSV",
        ingest_csv_name=Path(source_csv).name,
        sha256=norm["source_sha256"],
        rows=norm["rows"],
        columns_list=CANON_COLS,
    )

    # Docs: Data Dictionary and Stats from normalized DF
    df_norm = pd.read_parquet(interim_parquet)
    write_data_dictionary(Path("docs/QA/data_dictionary.md"), CANON_COLS)
    write_stats_report(Path("docs/QA/stats.md"), df_norm)
    write_nulls_audit(Path("docs/QA/nulls_audit.md"), df_norm)

    val = validate(
        interim_parquet,
        processed_dir,
        source_csv,
        write_csv=True,
        dataset_version=dataset_version,
    )
    typer.echo({"normalize": norm, "validate": val})


if __name__ == "__main__":
    app()

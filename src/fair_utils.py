from __future__ import annotations

import datetime as dt
from pathlib import Path
from typing import Iterable


def write_ingest_fair(
    target_md: Path,
    source_url: str,
    ingest_csv_name: str,
    sha256: str,
    rows: int,
    columns_list: Iterable[str],
    encoding: str = "UTF-8",
) -> None:
    target_md.parent.mkdir(parents=True, exist_ok=True)
    now_utc = dt.datetime.utcnow().replace(microsecond=0).isoformat() + "Z"
    cols = ", ".join(columns_list)
    content = f"""# Ingesta FAIR — PubChem Periodic Table

- Fuente: {source_url}
- Fecha/hora de ingesta (UTC): {now_utc}
- Archivo fuente: {ingest_csv_name}
- SHA256 del archivo fuente: {sha256}
- Encoding: {encoding}
- Filas detectadas: {rows}
- Columnas detectadas: {cols}

Notas:
- Mantener bytes crudos sin modificación si se persiste en data/raw.
- No inferir tipos en esta etapa; la normalización lo hará.
- Documentar cualquier incidencia (líneas vacías, BOM, separador, comillas).
"""
    target_md.write_text(content, encoding="utf-8")

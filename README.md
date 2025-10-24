# PTR V6 — PubChem Periodic Table (FAIR + IUPAC)

![CI](https://github.com/rober/PTR-V6/actions/workflows/ci.yml/badge.svg)

Dataset derivado del CSV oficial de PubChem, normalizado a un esquema canónico con normativa IUPAC, validado con Pandera, y acompañado de documentación FAIR y QA para uso científico-industrial.

## Estructura

- `src/`
  - `normalize_pubchem_ptable.py`: normaliza columnas/tipos y exporta `data/interim/*.parquet|csv`.
  - `schema_pubchem_ptable.py`: define el esquema Pandera (checks químicos y de formato).
  - `validate_pubchem_ptable.py`: valida y, si PASS, exporta `data/processed/` + QA + DataCard.
  - `run_pipeline.py`: ejecuta normalización + validación de punta a punta.
- `data/`
  - `interim/`: Parquet/CSV normalizados (no gobernados).
  - `processed/`: artefactos finales validados (gobernados).
- `docs/`
  - `FAIR/ingest_pubchem_ptable.md`: metadatos de ingesta (fuente, hash, encoding, shape).
  - `QA/report_data_validation.md`: reporte de validación con métricas y artefactos.
  - `QA/stats.md`: estadísticas descriptivas por columna (+ histogramas si matplotlib disponible).
  - `QA/nulls_audit.md`: auditoría de nulos con ranking por % y notas interpretativas.

## Requisitos

Python 3.10+ (probado en 3.13). Dependencias (pinned) en `requirements.txt`.

## Quickstart (Windows PowerShell)

```powershell
python -m venv .venv
. .\.venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install -r requirements.txt

# End-to-end: normalizar + validar
python src/run_pipeline.py --source-csv PubChemElements_all.csv --interim-parquet data/interim/pubchem_ptable_norm.parquet --interim-csv data/interim/pubchem_ptable_norm.csv --processed-dir data/processed

# (Opcional) Emitir con versión específica sin tocar el código
python src/run_pipeline.py --source-csv PubChemElements_all.csv --dataset-version v6_1
```

Artefactos esperados (v6):
- `data/processed/PTR_Master_PhysChem_FAIR_Validated_<version>.parquet`
- `data/processed/PTR_Master_PhysChem_FAIR_Validated_<version>.csv`
- `data/processed/PTR_Master_PhysChem_FAIR_Validated_<version>__DATACARD.csv`
- `docs/FAIR/ingest_pubchem_ptable.md` (relleno)
- `docs/QA/report_data_validation.md`
- `docs/QA/stats.md` (+ imágenes en `docs/QA/img/` si matplotlib disponible)
- `docs/QA/nulls_audit.md`

## Docker

Build y ejecución del pipeline dentro de un contenedor mínimo.

```powershell
# Construir imagen
docker build -t ptr-v6:latest .

# Ejecutar pipeline montando el workspace actual
docker run --rm -v ${PWD}:/app -w /app ptr-v6:latest \
  python src/run_pipeline.py --source-csv PubChemElements_all.csv \
  --interim-parquet data/interim/pubchem_ptable_norm.parquet \
  --interim-csv data/interim/pubchem_ptable_norm.csv \
  --processed-dir data/processed
```

Nota: La imagen usa backend gráfico headless (Agg). Si `matplotlib` está instalado (incluido en `requirements.txt`), se generarán histogramas en `docs/QA/img/` y se enlazarán desde `docs/QA/stats.md`.

## Extensibilidad (científico-industrial)

- Nuevas columnas o reglas: añadir al esquema en `schema_pubchem_ptable.py` (usar `pa.Column/pa.Check`).
- Normalizaciones adicionales: incorporar en `normalize_pubchem_ptable.py` (funciones `_clean_*`).
- Checks de negocio: agregar `pa.Check` personalizados (rango, relaciones, listas controladas).
- Versionado del dataset: usar `--dataset-version` para emitir una nueva etiqueta (p. ej., `v6_1`) sin editar código.

Sugerencia: mantenga cambios de esquema versionados (v6_1, v7_0) y registre en el DataCard el `schema_version` si se requiere trazabilidad estricta.

## Notas

- Gobernanza: no imputaciones; NA se preserva. Sólo se escribe a `processed/` si la validación es PASS.
- Unidades: g/mol (masa), pm (radio), eV (energías), K (temperaturas), g/cm³ (densidad).
- FAIR: registrar hash (SHA256), timestamp UTC y shape en `docs/FAIR/`.

## Criterios científicos (informativos)

El reporte QA incluye chequeos no bloqueantes basados en la configuración de `src/config.py`:

1) Coherencia `StandardState` vs temperatura ambiente `T_AMBIENT_K` (por defecto 298.15 K):

- Gas: si `BoilingPoint_K` está presente y es > 298.15 K, se señala como posible inconsistencia.
- Liquid: si `MeltingPoint_K` y `BoilingPoint_K` están presentes, se espera `MeltingPoint_K < 298.15 K < BoilingPoint_K`.
- Solid: si `MeltingPoint_K` está presente y es <= 298.15 K, se señala como posible inconsistencia.

2) Reglas físicas adicionales (informativo):
  - Orden térmico: se espera `MeltingPoint_K < BoilingPoint_K` cuando ambos existan; se excluyen símbolos listados en `SUBLIMATION_SYMBOLS` (p. ej., `As`).
  - Densidad vs estado: outliers heurísticos según `DENSITY_THRESHOLDS` por estado (`Gas.max`, `Liquid.min`, `Solid.min`).

Estos chequeos se aplican sólo cuando existen los datos; no afectan el PASS/FAIL del esquema y aparecen como secciones informativas en `docs/QA/report_data_validation.md`.

Configuración en tiempo de ejecución (opcional):
- Ambiente: `PTR_T_AMBIENT_K` (float, K), `PTR_DENSITY_THRESHOLDS` (JSON), `PTR_SUBLIMATION_SYMBOLS` (lista separada por comas). Si no se definen, se usan los valores de `src/config.py`.

## Instalación como paquete

Instalar en editable para usar el CLI `ptr-run`:

```powershell
pip install -r requirements.txt
pip install -e .

# Ejecutar CLI (equivale a python -m src.run_pipeline)
ptr-run --source-csv PubChemElements_all.csv `
  --interim-parquet data/interim/pubchem_ptable_norm.parquet `
  --interim-csv data/interim/pubchem_ptable_norm.csv `
  --processed-dir data/processed

# (Opcional) versión etiquetada
ptr-run --source-csv PubChemElements_all.csv --dataset-version v6_1
```

## Construir distribución (sdist/wheel)

```powershell
python -m build
# Artefactos en dist/ (ptr_v6-*.whl y ptr_v6-*.tar.gz)
```

Nota: Actualiza los enlaces del badge y URLs del proyecto en `pyproject.toml` si el repositorio real usa otro owner/nombre.

## Publicación

Consulta la guía `PUBLISHING.md` para pasos detallados de versionado, build y publicación en PyPI o un registry privado usando `twine`.

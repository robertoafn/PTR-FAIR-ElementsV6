# Archivos de código a copiar (nuevo proyecto mínimo)

Copie estos archivos desde este repositorio hacia su nueva carpeta manteniendo la estructura de carpetas.

- src/normalize_pubchem_ptable.py — Normalización determinista a columnas canónicas y Parquet interim
- src/schema_pubchem_ptable.py — Esquema Pandera (rango, regex, unicidad)
- src/validate_pubchem_ptable.py — Validación y, si PASS, escritura gobernada a data/processed y reporte QA

Opcionalmente, también puede copiar:
- docs/PLAYBOOK_PubChem_Normalizacion_Validacion.md — Guía paso a paso (operación manual)


# Artefactos temporales
*.tmp
*.log

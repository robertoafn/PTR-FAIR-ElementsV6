# Starter Kit — PTR (solo normalización y validación de PubChem)

Este paquete de arranque contiene la documentación y plantillas mínimas para iniciar un proyecto limpio centrado EXCLUSIVAMENTE en:
- Normalizar el CSV crudo de PubChem Periodic Table (IUPAC + higiene UTF-8)
- Validar el dataset (Pandera) y emitir artefactos gobernados

Copie los archivos de este Starter Kit a su nueva carpeta y siga el playbook.

## Qué copiar a la nueva carpeta

- docs/
  - PLAYBOOK_PubChem_Normalizacion_Validacion.md (guía operativa completa)
  - FAIR/
    - ingest_pubchem_ptable_TEMPLATE.md (plantilla FAIR)
  - QA/
    - report_data_validation_TEMPLATE.md (plantilla QA)
- .gitignore (use el contenido de STARTER_KIT_GITIGNORE.txt)
- requirements.txt (use STARTER_KIT_REQUIREMENTS.txt)

Además, desde este repositorio, copie los siguientes scripts (o re-utilícelos como referencia):
- src/normalize_pubchem_ptable.py
- src/schema_pubchem_ptable.py
- src/validate_pubchem_ptable.py

Estructura mínima esperada en el nuevo proyecto:
- data/
  - raw/ (opcional: si guarda ingesta cruda)
  - interim/ (normalización a Parquet)
  - processed/ (salidas validadas)
- docs/
  - FAIR/ (proveniencia)
  - QA/ (reportes de validación)
- src/ (los tres scripts mencionados)

## Flujo operacional resumido

1) Coloque PubChemElements_all.csv en la raíz del nuevo proyecto.
2) Ejecute la normalización para generar data/interim/pubchem_ptable_norm.parquet.
3) Ejecute la validación; si PASS, se escriben data/processed/*.csv|parquet y docs/QA/report_data_validation.md.
4) Complete docs/FAIR/ingest_pubchem_ptable.md a partir de la plantilla (URL, fecha/hora UTC, SHA256, filas, columnas, encoding).

## Requisitos (pinned)

Use el contenido de STARTER_KIT_REQUIREMENTS.txt para crear su requirements.txt:
- numpy==2.0.2
- pandas==2.3.3
- pandera==0.26.1
- pyarrow==21.0.0
- typer==0.12.5
- click==8.1.7
- pytest==8.3.3 (opcional si corre tests)

## Reglas de gobernanza

- No inferir datos; valores ausentes permanecen NA.
- Solo escribir en processed si validación PASS.
- PK=AtomicNumber (1..118, único); SK=Symbol (regex IUPAC), ElementName no se usa para merges.
- Unidades: AtomicMass_g_mol en g/mol; no hacer conversiones sin fuente explícita.

## Referencia

- Guía detallada: docs/PLAYBOOK_PubChem_Normalizacion_Validacion.md
# Plantilla QA — Reporte de Validación (Pandera)

Estado: <PASS|FAIL>

Resumen:
- Filas: <n>
- Columnas: <n>
- Reglas clave:
  - AtomicNumber: entero [1..118], único, no nulo
  - Symbol: regex ^[A-Z][a-z]{0,2}$, no nulo
  - Group: 1–18 o NA; Period: 1–7
  - AtomicMass_g_mol: > 0 o NA

Detalles:
- Duplicados en AtomicNumber: <0|k>
- Violaciones de regex en Symbol: <0|k>
- Rango inválido en Group/Period: <0|k>
- Mass <= 0 (no NA): <0|k>

Artefactos:
- data/processed/PTR_Master_PhysChem_FAIR_Validated_v5_0.csv — SHA256: <sha>
- data/processed/PTR_Master_PhysChem_FAIR_Validated_v5_0.parquet

Observaciones y acciones correctivas:
- <bullet points>

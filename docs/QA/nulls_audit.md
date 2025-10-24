# Auditoría de Nulos — PTR v6

Total de filas: 118

| Columna | dtype | non-null | nulls | %nulls | distinct | nota |
|---|---|---:|---:|---:|---:|---|
| ElectronAffinity_eV | Float64 | 57 | 61 | 51.7% | 54 | ALTA AUSENCIA (esperable en fuentes públicas para ciertas propiedades); no imputar |
| BoilingPoint_K | Float64 | 93 | 25 | 21.2% | 92 | AUSENCIA MODERADA; documentada como NA; evaluar fuentes alternativas si es crítico |
| Electronegativity_Pauling | Float64 | 95 | 23 | 19.5% | 69 | AUSENCIA MODERADA; documentada como NA; evaluar fuentes alternativas si es crítico |
| Density_g_cm3 | Float64 | 96 | 22 | 18.6% | 94 | AUSENCIA MODERADA; documentada como NA; evaluar fuentes alternativas si es crítico |
| AtomicRadius_pm | Float64 | 99 | 19 | 16.1% | 66 | AUSENCIA MODERADA; documentada como NA; evaluar fuentes alternativas si es crítico |
| IonizationEnergy_eV | Float64 | 102 | 16 | 13.6% | 101 | AUSENCIA MODERADA; documentada como NA; evaluar fuentes alternativas si es crítico |
| MeltingPoint_K | Float64 | 103 | 15 | 12.7% | 102 | AUSENCIA MODERADA; documentada como NA; evaluar fuentes alternativas si es crítico |
| CPKHexColor | string | 107 | 11 | 9.3% | 107 | BAJA AUSENCIA; cobertura adecuada |
| StandardState | string | 109 | 9 | 7.6% | 3 | BAJA AUSENCIA; cobertura adecuada |
| OxidationStates | string | 117 | 1 | 0.8% | 43 | BAJA AUSENCIA; cobertura adecuada |
| AtomicMass_g_mol | Float64 | 118 | 0 | 0.0% | 118 | BAJA AUSENCIA; cobertura adecuada |
| AtomicNumber | Int64 | 118 | 0 | 0.0% | 118 | BAJA AUSENCIA; cobertura adecuada |
| ElectronConfiguration | string | 118 | 0 | 0.0% | 118 | BAJA AUSENCIA; cobertura adecuada |
| ElementName | string | 118 | 0 | 0.0% | 118 | BAJA AUSENCIA; cobertura adecuada |
| GroupBlock | string | 118 | 0 | 0.0% | 10 | BAJA AUSENCIA; cobertura adecuada |
| Symbol | object | 118 | 0 | 0.0% | 118 | BAJA AUSENCIA; cobertura adecuada |
| YearDiscovered | string | 118 | 0 | 0.0% | 76 | BAJA AUSENCIA; cobertura adecuada |

## Top 5 columnas con mayor % de nulos
- ElectronAffinity_eV: 61 nulos (51.7%) — ALTA AUSENCIA (esperable en fuentes públicas para ciertas propiedades); no imputar
- BoilingPoint_K: 25 nulos (21.2%) — AUSENCIA MODERADA; documentada como NA; evaluar fuentes alternativas si es crítico
- Electronegativity_Pauling: 23 nulos (19.5%) — AUSENCIA MODERADA; documentada como NA; evaluar fuentes alternativas si es crítico
- Density_g_cm3: 22 nulos (18.6%) — AUSENCIA MODERADA; documentada como NA; evaluar fuentes alternativas si es crítico
- AtomicRadius_pm: 19 nulos (16.1%) — AUSENCIA MODERADA; documentada como NA; evaluar fuentes alternativas si es crítico

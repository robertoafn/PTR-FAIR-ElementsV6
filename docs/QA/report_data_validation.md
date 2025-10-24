# Reporte de Validación (Pandera)


Estado: PASS


Dataset: PTR_Master_PhysChem_FAIR_Validated_v6_1

Versión dataset: v6_1

Versión esquema: 1.0.0

Resumen:
- Filas: 118
- Columnas: 17
- Duplicados en AtomicNumber: 0
- Nulos en AtomicNumber: 0

Detalles:
- Sin fallos registrados por el esquema

Artefactos:
- PTR_Master_PhysChem_FAIR_Validated_v6_1.csv
- PTR_Master_PhysChem_FAIR_Validated_v6_1.parquet
- SHA256 (CSV fuente): efcadb3dd180bd06fc0fa069a81082e86553ba2b8b5d679b7827bb8c03afd3ce

Observaciones y acciones correctivas:
- 

Chequeo científico (informativo): StandardState vs T=298.15 K
- Sin incoherencias detectadas con datos disponibles

Reglas físicas adicionales (informativo)
- Orden térmico Mp<Bp: sin problemas detectados cuando ambos existen
- Densidad vs estado: sin outliers según umbrales heurísticos

Resumen por columna:
- AtomicNumber: dtype=Int64; nulls=0; distinct=118; min=1; max=118
- Symbol: dtype=object; nulls=0; distinct=118
- ElementName: dtype=string; nulls=0; distinct=118
- AtomicMass_g_mol: dtype=Float64; nulls=0; distinct=118; min=1.008; max=295.216
- ElectronConfiguration: dtype=string; nulls=0; distinct=118
- Electronegativity_Pauling: dtype=Float64; nulls=23; distinct=69; min=0.7; max=3.98
- AtomicRadius_pm: dtype=Float64; nulls=19; distinct=66; min=120.0; max=348.0
- IonizationEnergy_eV: dtype=Float64; nulls=16; distinct=101; min=3.894; max=24.587
- ElectronAffinity_eV: dtype=Float64; nulls=61; distinct=54; min=0.079; max=3.617
- OxidationStates: dtype=string; nulls=1; distinct=43
- StandardState: dtype=string; nulls=9; distinct=3
- MeltingPoint_K: dtype=Float64; nulls=15; distinct=102; min=0.95; max=3823.0
- BoilingPoint_K: dtype=Float64; nulls=25; distinct=92; min=4.22; max=5869.0
- Density_g_cm3: dtype=Float64; nulls=22; distinct=94; min=8.988e-05; max=22.57
- GroupBlock: dtype=string; nulls=0; distinct=10
- YearDiscovered: dtype=string; nulls=0; distinct=76
- CPKHexColor: dtype=string; nulls=11; distinct=107
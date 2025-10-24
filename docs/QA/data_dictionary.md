# Diccionario de Datos — PTR v6


| Columna | Tipo | Unidad | Descripción | Normalización | Validación |
|---|---|---|---|---|---|
| AtomicNumber | Int64 |  | Número atómico (PK) | rename; to_int; | in_range[1..118]; unique; not_null |
| Symbol | string |  | Símbolo IUPAC (SK) | strip; case-normalize; | regex ^[A-Z][a-z]{0,2}$; whitelist IUPAC; not_null |
| ElementName | string |  | Nombre del elemento | rename; |  |
| AtomicMass_g_mol | Float64 | g/mol | Masa atómica estándar | rename; to_float; | > 0 or NA |
| ElectronConfiguration | string |  | Configuración electrónica | rename; |  |
| Electronegativity_Pauling | Float64 | Pauling | Electronegatividad (Pauling) | rename; to_float; | >= 0 or NA |
| AtomicRadius_pm | Float64 | pm | Radio atómico (pm) | rename; to_float; | >= 0 or NA |
| IonizationEnergy_eV | Float64 | eV | Energía de ionización (eV) | rename; to_float; | >= 0 or NA |
| ElectronAffinity_eV | Float64 | eV | Afinidad electrónica (eV) | rename; to_float; | float or NA |
| OxidationStates | string |  | Estados de oxidación reportados | rename; |  |
| StandardState | string |  | Estado estándar (S/L/G) | rename; map to {Solid,Liquid,Gas}; | in {Solid,Liquid,Gas} or NA |
| MeltingPoint_K | Float64 | K | Punto de fusión (K) | rename; to_float; | >= 0 or NA |
| BoilingPoint_K | Float64 | K | Punto de ebullición (K) | rename; to_float; | >= 0 or NA |
| Density_g_cm3 | Float64 | g/cm3 | Densidad (g/cm³) | rename; to_float; | >= 0 or NA |
| GroupBlock | string |  | Bloque/grupo químico (categoría) | rename; | allowed set |
| YearDiscovered | string |  | Año de descubrimiento (o 'Ancient') | rename; keep string; |  |
| CPKHexColor | string | hex | Color CPK (hex) | rename; uppercase; strip '#'; | regex 6-hex or NA |

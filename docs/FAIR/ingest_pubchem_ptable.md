# Ingesta FAIR — PubChem Periodic Table

- Fuente: https://pubchem.ncbi.nlm.nih.gov/rest/pug/periodictable/CSV
- Fecha/hora de ingesta (UTC): 2025-10-24T01:55:49Z
- Archivo fuente: PubChemElements_all.csv
- SHA256 del archivo fuente: efcadb3dd180bd06fc0fa069a81082e86553ba2b8b5d679b7827bb8c03afd3ce
- Encoding: UTF-8
- Filas detectadas: 118
- Columnas detectadas: AtomicNumber, Symbol, ElementName, AtomicMass_g_mol, ElectronConfiguration, Electronegativity_Pauling, AtomicRadius_pm, IonizationEnergy_eV, ElectronAffinity_eV, OxidationStates, StandardState, MeltingPoint_K, BoilingPoint_K, Density_g_cm3, GroupBlock, YearDiscovered, CPKHexColor

Notas:
- Mantener bytes crudos sin modificación si se persiste en data/raw.
- No inferir tipos en esta etapa; la normalización lo hará.
- Documentar cualquier incidencia (líneas vacías, BOM, separador, comillas).

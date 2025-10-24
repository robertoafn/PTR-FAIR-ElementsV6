# Plantilla FAIR — Ingesta PubChem Periodic Table

Complete esta plantilla al realizar la ingesta en el nuevo proyecto.

- Fuente: https://pubchem.ncbi.nlm.nih.gov/rest/pug/periodictable/CSV (o CSV descargado oficial)
- Fecha/hora de ingesta (UTC): YYYY-MM-DD HH:MM:SS
- Archivo fuente: <ruta/nombre>
- SHA256 del archivo fuente: <sha256>
- Encoding: UTF-8 (recomendado)
- Filas detectadas: <n>
- Columnas detectadas: <lista separada por comas>

Notas:
- Mantener bytes crudos sin modificación si se persiste en data/raw.
- No inferir tipos en esta etapa; la normalización lo hará.
- Documentar cualquier incidencia (líneas vacías, BOM, separador, comillas).
# Minimal Dockerfile for PTR V6 pipeline
FROM python:3.11.9-slim

WORKDIR /app

# System deps (optional)
RUN pip install --no-cache-dir --upgrade pip

# Copy project
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN pip install --no-cache-dir .

LABEL org.opencontainers.image.title="ptr-v6" \
	org.opencontainers.image.description="PubChem Periodic Table normalized + validated (FAIR + IUPAC)" \
	org.opencontainers.image.licenses="MIT"

# Default command: run pipeline (expects csv mounted at /data)
# Usage example:
# docker run --rm -v %cd%:/app -w /app ptr-v6:latest \
#   python src/run_pipeline.py --source-csv PubChemElements_all.csv \
#   --interim-parquet data/interim/pubchem_ptable_norm.parquet \
#   --interim-csv data/interim/pubchem_ptable_norm.csv \
#   --processed-dir data/processed
HEALTHCHECK --interval=30s --timeout=5s --retries=3 CMD ptr-run --help > /dev/null || exit 1

CMD ["ptr-run", "--source-csv", "PubChemElements_all.csv", "--interim-parquet", "data/interim/pubchem_ptable_norm.parquet", "--interim-csv", "data/interim/pubchem_ptable_norm.csv", "--processed-dir", "data/processed"]

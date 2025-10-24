# Publicación del paquete (PyPI o registry privado)

Esta guía explica cómo versionar, construir y publicar el paquete `ptr-v6` en PyPI o en un registry privado. Usa PowerShell en Windows.

## 1) Requisitos

- Cuenta en PyPI (o URL/credenciales del registry privado)
- Token (recomendado) y `twine` instalado

Instalar dependencias de build y twine:

```powershell
pip install -r requirements.txt
pip install twine
```

## 2) Versionado semántico

- Actualiza `version` en `pyproject.toml` (por ejemplo, `0.1.1`)
- Crea un tag de Git correspondiente (opcional, recomendado):

```powershell
git add pyproject.toml
git commit -m "chore(release): bump version to 0.1.1"
git tag v0.1.1
git push origin HEAD --tags
```

## 3) Construir artefactos

```powershell
python -m build
# Resultado: dist/ptr_v6-<version>-py3-none-any.whl y dist/ptr_v6-<version>.tar.gz
```

## 4) Configurar credenciales

Usar variables de entorno (recomendado):

```powershell
$env:TWINE_USERNAME = "__token__"
$env:TWINE_PASSWORD = "pypi-XXXXXXXXXXXXXXXXXXXXXXXXXXXX"
```

O bien, usar `~/.pypirc` (menos recomendado en entornos compartidos):

```
[distutils]
index-servers =
    pypi

[pypi]
repository = https://upload.pypi.org/legacy/
username = __token__
password = pypi-XXXXXXXXXXXXXXXXXXXXXXXXXXXX
```

Para un registry privado, cambia `repository` a su URL.

## 5) Publicar con twine

```powershell
python -m twine upload dist/*
```

Para un índice de prueba (TestPyPI):

```powershell
python -m twine upload --repository-url https://test.pypi.org/legacy/ dist/*
```

## 6) Verificación

- Instala desde PyPI/TestPyPI en un entorno limpio:

```powershell
python -m venv .venv-test
. .\.venv-test\Scripts\Activate.ps1
pip install ptr-v6  # o desde TestPyPI: pip install --index-url https://test.pypi.org/simple/ ptr-v6
ptr-run --help
```

## 7) Buenas prácticas

- Mantener CHANGELOG y usar mensajes de commit claros.
- Publicar desde CI (workflow en tags) para mayor trazabilidad.
- Usar versiones inmutables; evitar re-subir la misma versión.

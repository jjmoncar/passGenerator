# Generador de contraseñas seguras

Aplicación web Flask para generar contraseñas aleatorias, frases, pronunciables y PIN, disponible en español, portugués brasileño e inglés.

## Ejecución

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Abre `http://127.0.0.1:5000`.

## Pruebas

```bash
.venv/bin/pytest -q
```

La aplicación usa `secrets` para generar valores criptográficamente aleatorios, no registra ni almacena contraseñas y devuelve `Cache-Control: no-store`. Para despliegue público debe ejecutarse detrás de un servidor HTTPS.

# Scraper de precios en Python

Aplicación de consola que extrae nombre, precios y descuento de una página de
producto de Walmart Costa Rica, con login simulado y utilidades de hashing.
Proyecto universitario de programación, 2026

## Funcionalidades
- **Login demo:** usuario validado con regex (correo institucional) y contraseña
  aleatoria generada con `secrets`, oculta al escribirla con `getpass`
- **Hash SHA-256** de contraseñas con `hashlib`
- **Scraping** con `requests` + `BeautifulSoup`:
  - Nombre del producto desde `<h1>`, con respaldo en datos estructurados JSON-LD
  - Precios en colones y descuento extraídos con regex (o calculado si falta)
  - Timeout, User-Agent y manejo de errores de conexión y HTTP

## Tecnologías
- Python 3.x
- requests y BeautifulSoup4 (únicas dependencias externas; el resto es stdlib)

## Cómo ejecutar
```bash
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt
python scraper.py
```
El programa genera y muestra una contraseña al iniciar (requisito académico del
caso). Úsala para iniciar sesión con un usuario `soloLetras@myfide.com`.
Ejecutar desde terminal: `getpass` no funciona bien en la consola de algunos IDE.


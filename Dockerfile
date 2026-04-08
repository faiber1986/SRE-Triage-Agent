# Usamos una imagen ligera de Python pero que soporta compilaciones complejas
FROM python:3.11-slim

# SRE Best Practice: Instalar dependencias del sistema necesarias para ChromaDB y utilidades
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Instalar el gestor de paquetes uv
RUN pip install --no-cache-dir uv

# Copiamos la definición del proyecto
COPY pyproject.toml ./

# Copiamos todo el código fuente y la carpeta data (si existe)
COPY . .

# Usamos uv para sincronizar e instalar todas las dependencias en el entorno del contenedor
# Esto leerá tu pyproject.toml y descargará todo rápidamente
RUN uv sync

# Exponer el puerto donde corre FastAPI
EXPOSE 8000

# Arrancar la aplicación a través del entorno virtual manejado por uv
CMD ["uv", "run", "main.py"]
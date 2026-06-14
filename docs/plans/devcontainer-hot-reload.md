# Plan: Entorno de Desarrollo con Hot-Reload en Contenedores

## Context

El problema es clásico del desarrollo con Docker: los Dockerfiles actuales de TraceMoney
producen **imágenes de producción** (build estático de Next.js, uvicorn sin --reload,
código copiado en tiempo de build). Cualquier cambio en el código fuente obliga a
reconstruir la imagen completa.

**Solución estándar de la industria**: separar imagen de producción (inmutable) del
entorno de desarrollo (código montado como volumen + proceso con reload automático).
Los dos mecanismos son complementarios y ambos se usan:

1. **`compose.override.yml`** — Docker Compose lo fusiona automáticamente con
   `compose.yml` al ejecutar `docker compose up`. Contiene overrides de desarrollo:
   volúmenes, comandos dev, usuario root para evitar problemas de permisos en Windows.
2. **`.devcontainer/devcontainer.json`** — Especificación de VS Code Dev Containers /
   GitHub Codespaces. Permite abrir el workspace completo *dentro* del contenedor del
   backend con IntelliSense, debugging y extensiones funcionando en el entorno Linux.

La imagen de producción (`compose.yml` + Dockerfiles existentes) **no se toca**.

---

## Archivos a crear / modificar

### 1. `frontend/Dockerfile` — agregar target `dev`

Añadir un stage `dev` después del stage `deps` existente. El stage de producción no cambia.

```dockerfile
# ── Dev stage ────────────────────────────────────────────────────
FROM node:20-alpine AS dev
WORKDIR /app
COPY --from=deps /app/node_modules ./node_modules
CMD ["npm", "run", "dev"]
```

> El stage `dev` no copia el código fuente porque el compose.override lo monta como
> volumen. Así `npm run dev` usa el código del host en tiempo real.

---

### 2. `compose.override.yml` (nuevo, en la raíz)

Docker Compose fusiona este archivo automáticamente. Solo declara las diferencias de desarrollo.

```yaml
services:
  backend:
    # Overrides: monta fuentes, activa --reload, corre como root (permisos Windows)
    user: root
    volumes:
      - .:/app
    entrypoint:
      - sh
      - -c
      - |
        alembic upgrade head
        python scripts/seed_categories.py
        uvicorn main:app --host 0.0.0.0 --port 8000 --reload

  frontend:
    build:
      target: dev                         # usa el nuevo stage dev del Dockerfile
    volumes:
      - ./frontend:/app                   # código fuente del host → contenedor
      - /app/node_modules                 # volumen anónimo: preserva node_modules del contenedor
    environment:
      NEXT_PUBLIC_API_URL: http://localhost:8000/api/v1
    command: npm run dev
```

**Por qué `user: root` en backend**: en Windows, los archivos montados por volumen
pertenecen a root dentro del contenedor. `appuser` (sin privilegios) no puede leerlos.
Esto solo aplica al entorno de desarrollo.

**Por qué volumen anónimo `/app/node_modules`**: en Windows los `node_modules` contienen
binarios compilados para Linux. Si el host los sobreescribiera, el build fallaría. El
volumen anónimo "tapa" ese directorio para que Docker use los que instaló en la imagen.

---

### 3. `.devcontainer/devcontainer.json` (nuevo)

Configura VS Code Dev Containers para abrir el workspace dentro del contenedor backend.

```json
{
  "name": "TraceMoney Dev",
  "dockerComposeFile": ["../compose.yml", "../compose.override.yml"],
  "service": "backend",
  "workspaceFolder": "/app",
  "forwardPorts": [8000, 3000, 5432],
  "postStartCommand": "",
  "customizations": {
    "vscode": {
      "extensions": [
        "ms-python.python",
        "ms-python.vscode-pylance",
        "charliermarsh.ruff",
        "ms-python.mypy-type-checker"
      ],
      "settings": {
        "python.defaultInterpreterPath": "/usr/local/bin/python"
      }
    }
  }
}
```

---

## Flujo de trabajo resultante

### Sin VS Code Dev Containers (más simple):
```bash
# Levantar todo con hot-reload (fusiona compose.yml + compose.override.yml)
docker compose up

# Editar cualquier archivo .py → uvicorn recarga automáticamente
# Editar cualquier archivo .tsx/.ts → Next.js recarga automáticamente
# No se necesita reconstruir nada
```

### Con VS Code Dev Containers:
1. Instalar extensión "Dev Containers" en VS Code
2. `Ctrl+Shift+P` → "Dev Containers: Reopen in Container"
3. VS Code abre todo dentro del contenedor: Python interpreter, linting, debugging nativos

---

## Verificación

1. `docker compose up` — debe arrancar los 3 servicios sin errores
2. Editar `src/contexts/expenses/domain/expense/expense.py` → observar en logs que
   uvicorn imprime `Detected file change in ...` y recarga sin reiniciar el contenedor
3. Editar `frontend/app/gastos/page.tsx` → el navegador en `localhost:3000` debe
   reflejar el cambio en < 2 segundos vía HMR (Hot Module Replacement)
4. `docker compose down` luego `docker compose -f compose.yml up` (sin override) →
   debe levantar la imagen de producción exactamente igual que antes (sin cambios)

# Levantar el backend con HTTPS y acceso desde toda la red local

Guía para exponer la API de TraceMoney sobre **HTTPS**, escuchando en **todas las
interfaces de red** (no solo `localhost`), de modo que otros dispositivos de la LAN
(teléfono, otra laptop) puedan consumirla. Incluye el manejo de **CORS** asociado.

> Contexto del repo: el backend es FastAPI (`main.py` → `src/web/app_factory.py`),
> se sirve con Uvicorn y la configuración se lee con pydantic-settings desde
> `.env` (`src/shared/infrastructure/settings.py`). El frontend Next.js corre en
> `:3000` y apunta al backend vía `NEXT_PUBLIC_API_URL`.

---

## TL;DR

| Quiero… | Hago… |
|---|---|
| Escuchar en toda la red | Uvicorn ya usa `--host 0.0.0.0` (`main.py`, `docker-entrypoint.sh`) |
| HTTPS sin tocar el backend | Poner **Caddy** como reverse proxy (`Caddyfile` ya incluido) |
| HTTPS directo en Uvicorn | `--ssl-keyfile` / `--ssl-certfile` con `mkcert` |
| Que el navegador no bloquee | Añadir los orígenes `https://IP:3000` a `CORS_ORIGINS` |
| Acceso desde otro equipo | Abrir el puerto en el **firewall de Windows** |

---

## 1. Escuchar en todas las interfaces de red (`0.0.0.0`)

`0.0.0.0` significa "todas las interfaces", frente a `127.0.0.1` que solo acepta
conexiones de la propia máquina. El proyecto **ya está configurado así**:

- `main.py` → `uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)`
- `docker-entrypoint.sh` → `uvicorn main:app --host 0.0.0.0 --port 8000 --workers 1`

Para arrancar en local (fuera de Docker):

```bash
.venv\Scripts\activate
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

Averigua tu IP de LAN (la usarás en CORS y en el frontend):

```powershell
ipconfig          # Windows  → busca "Dirección IPv4", ej. 192.168.1.100
# ip a            # Linux/Mac
```

Desde otro dispositivo de la red ya podrías llegar a `http://192.168.1.100:8000/health`
— pero en **HTTP plano**. Para HTTPS sigue una de las dos opciones siguientes.

---

## 2. HTTPS — Opción A (recomendada): Caddy como reverse proxy

Es la vía que el repo ya contempla (`Caddyfile`). Caddy termina el TLS y reenvía
en texto plano al backend dentro de la red de Docker. Ventaja: el backend no
necesita saber nada de certificados, y obtienes redirección 80→443 gratis.

`Caddyfile` actual:

```caddy
:443 {
    tls internal            # Caddy emite un certificado desde su CA local
    reverse_proxy backend:8000
}

:80 {
    redir https://{host}{uri} permanent
}
```

### Servicio de Caddy en `compose.yml`

Añade (o descomenta) el servicio junto con `backend`:

```yaml
  caddy:
    image: caddy:2-alpine
    restart: unless-stopped
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./Caddyfile:/etc/caddy/Caddyfile:ro
      - caddy_data:/data          # persiste la CA y certificados
      - caddy_config:/config
    depends_on:
      backend:
        condition: service_healthy
    networks:
      - tracemoney

volumes:
  pgdata:
  caddy_data:
  caddy_config:
```

Levanta el stack:

```bash
docker compose up -d --build
```

Ahora la API responde en:

- `https://localhost/api/v1/...` (desde la máquina host)
- `https://192.168.1.100/api/v1/...` (desde la red local — sin puerto, Caddy usa 443)

### Confiar en el certificado de la CA de Caddy

`tls internal` genera un certificado firmado por la CA local de Caddy. En el equipo
host suele instalarse solo; en **otros dispositivos** verás "no seguro" hasta que
instales la CA raíz. Extráela del contenedor e instálala como CA de confianza:

```bash
docker compose cp caddy:/data/caddy/pki/authorities/local/root.crt ./caddy-root.crt
```

- **Windows**: doble clic en `caddy-root.crt` → "Instalar certificado" → "Equipo
  local" → "Entidades de certificación raíz de confianza".
- **Android/iOS**: transfiere el `.crt` e instálalo en ajustes de seguridad
  (certificado de CA).

---

## 3. HTTPS — Opción B: TLS directo en Uvicorn (sin Caddy)

Útil para desarrollo local sin Docker. Genera certificados válidos para tu IP/host
con **mkcert** (instala una CA de confianza local automáticamente):

```bash
# Instalar mkcert una sola vez (con Chocolatey en Windows)
choco install mkcert
mkcert -install

# Certificado para localhost + tu IP de LAN
mkcert localhost 127.0.0.1 192.168.1.100
# genera p.ej. localhost+2.pem (cert) y localhost+2-key.pem (key)
```

Arranca Uvicorn con TLS, escuchando en toda la red:

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 \
  --ssl-certfile localhost+2.pem \
  --ssl-keyfile  localhost+2-key.pem
```

La API queda en `https://192.168.1.100:8000/api/v1/...`.

> No subas los `.pem` al repo: añádelos a `.gitignore` (`*.pem`).

---

## 4. CORS — permitir los orígenes correctos

El middleware vive en `src/web/app_factory.py` y lee la lista desde settings:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,   # ← desde CORS_ORIGINS
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

`cors_origins` se define en `src/shared/infrastructure/settings.py` (default
`["http://localhost:3000"]`) y se sobreescribe con la variable de entorno
**`CORS_ORIGINS`**, que pydantic-settings parsea como **JSON**.

### Reglas clave

1. El origen debe coincidir **exacto**: esquema + host + puerto. `http://` y
   `https://`, y `localhost` vs `192.168.1.100`, son orígenes **distintos**.
2. Con `allow_credentials=True` **no se puede** usar el comodín `"*"`: hay que
   listar cada origen explícitamente.
3. El origen es el del **frontend** (quien hace la petición), no el del backend.

### Valor recomendado de `CORS_ORIGINS`

En tu `.env` (formato JSON, una sola línea):

```dotenv
CORS_ORIGINS=["http://localhost:3000","https://localhost:3000","http://192.168.1.100:3000","https://192.168.1.100:3000"]
```

En `compose.yml` (interpolando `HOST_IP` desde `compose.env`):

```yaml
    environment:
      CORS_ORIGINS: '["http://localhost:3000","http://${HOST_IP:-localhost}:3000","https://${HOST_IP:-localhost}:3000"]'
```

> Sustituye `192.168.1.100` por tu IP real (ver `compose.env.example` → `HOST_IP`).

---

## 5. Configurar el frontend para apuntar al backend HTTPS

El cliente HTTP usa `NEXT_PUBLIC_API_URL` (`frontend/.env.local`). Ajústalo según
la opción de HTTPS elegida:

```dotenv
# Opción A (Caddy, sin puerto → 443):
NEXT_PUBLIC_API_URL=https://192.168.1.100/api/v1

# Opción B (Uvicorn TLS directo en :8000):
NEXT_PUBLIC_API_URL=https://192.168.1.100:8000/api/v1
```

> Es una variable `NEXT_PUBLIC_*`: se incrusta en **build time**. Tras cambiarla,
> reconstruye/reinicia el frontend (`npm run dev` la recoge al reiniciar; en Docker,
> pásala como build arg, tal como ya hace `compose.yml`).

---

## 6. Firewall de Windows (acceso desde otros dispositivos)

Aunque Uvicorn escuche en `0.0.0.0`, el firewall de Windows puede bloquear las
conexiones entrantes. Abre los puertos necesarios (PowerShell **como administrador**):

```powershell
# Caddy (Opción A)
New-NetFirewallRule -DisplayName "TraceMoney HTTPS" -Direction Inbound -Protocol TCP -LocalPort 443 -Action Allow
New-NetFirewallRule -DisplayName "TraceMoney HTTP"  -Direction Inbound -Protocol TCP -LocalPort 80  -Action Allow

# Uvicorn directo (Opción B) y frontend dev
New-NetFirewallRule -DisplayName "TraceMoney API"      -Direction Inbound -Protocol TCP -LocalPort 8000 -Action Allow
New-NetFirewallRule -DisplayName "TraceMoney Frontend" -Direction Inbound -Protocol TCP -LocalPort 3000 -Action Allow
```

Asegúrate además de que la red de Windows esté marcada como **"Privada"** (no
"Pública"), o las reglas de entrada seguirán bloqueadas.

---

## 7. Verificación

```bash
# Health desde el propio host
curl -k https://localhost/health            # Opción A (Caddy)
curl -k https://localhost:8000/health       # Opción B (Uvicorn TLS)

# Desde otro dispositivo de la red
curl -k https://192.168.1.100/health        # -k ignora la validación de CA al probar

# Probar CORS (preflight): debe responder con Access-Control-Allow-Origin
curl -k -X OPTIONS https://192.168.1.100/api/v1/expenses \
  -H "Origin: https://192.168.1.100:3000" \
  -H "Access-Control-Request-Method: GET" -i
```

`-k` solo para diagnóstico; en el navegador instala la CA (paso 2) para evitar la
advertencia de "no seguro".

---

## Resumen de variables de entorno

| Variable | Archivo | Ejemplo | Para qué |
|---|---|---|---|
| `CORS_ORIGINS` | `.env` / `compose.yml` | `["https://192.168.1.100:3000", ...]` | Orígenes permitidos por CORS (JSON) |
| `DATABASE_URL` | `.env` | `postgresql+asyncpg://postgres:password@db:5432/tracemoney` | Conexión a Postgres |
| `ENVIRONMENT` | `.env` | `development` | Entorno de ejecución |
| `HOST_IP` | `compose.env` | `192.168.1.100` | IP de LAN interpolada en `compose.yml` (no la lee pydantic) |
| `NEXT_PUBLIC_API_URL` | `frontend/.env.local` | `https://192.168.1.100/api/v1` | URL del backend que usa el frontend |

---

## Checklist

- [ ] Uvicorn escucha en `0.0.0.0` (ya por defecto).
- [ ] HTTPS vía Caddy (Opción A) **o** TLS directo en Uvicorn (Opción B).
- [ ] CA local instalada y de confianza en cada dispositivo cliente.
- [ ] `CORS_ORIGINS` lista todos los orígenes `http/https` × `localhost/IP`.
- [ ] `NEXT_PUBLIC_API_URL` apunta al esquema/puerto correcto.
- [ ] Puertos abiertos en el firewall y red marcada como "Privada".
- [ ] `curl` de `/health` y preflight de CORS responden OK.

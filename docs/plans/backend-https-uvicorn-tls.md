# Backend con HTTPS sobre Uvicorn (TLS directo, sin Docker)

Implementación de la **Opción B** de `backend-https-red-local.md`: servir la API de
TraceMoney sobre **HTTPS directamente desde Uvicorn**, escuchando en **todas las
interfaces** (`0.0.0.0`) para que otros dispositivos de la LAN puedan consumirla,
sin reverse proxy ni Docker.

> Este documento describe la configuración **ya aplicada** en el repo. Reprodúcela
> en otra máquina ajustando la IP de LAN y regenerando los certificados.

Datos del entorno donde se configuró:

- IP de LAN (Wi-Fi): **192.168.100.20**
- TLS toolchain: **OpenSSL 3.5.6** (incluido en Git Bash / `mingw64`)
- `mkcert` **no** disponible → se usó OpenSSL para un certificado autofirmado.

---

## Resultado

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 \
  --ssl-certfile certs/dev-cert.pem --ssl-keyfile certs/dev-key.pem
```

…o simplemente `python main.py` (lee las rutas SSL desde `.env`). La API queda en:

- `https://localhost:8000/api/v1/...`
- `https://192.168.100.20:8000/api/v1/...` (desde cualquier equipo de la red local)

---

## Cambios aplicados en el repo

| Archivo | Cambio |
|---|---|
| `certs/dev-cert.pem`, `certs/dev-key.pem` | Certificado autofirmado + llave (gitignored) |
| `src/shared/infrastructure/settings.py` | Nuevos settings `host`, `port`, `ssl_certfile`, `ssl_keyfile` |
| `main.py` | `uvicorn.run(...)` pasa host/port/SSL desde settings |
| `.env` | `CORS_ORIGINS` + `SSL_CERTFILE` + `SSL_KEYFILE` |
| `.env.example` | Documenta las variables nuevas (comentadas) |
| `.gitignore` | Ignora `certs/` y `*.pem` |

> El middleware CORS ya existía en `src/web/app_factory.py` leyendo
> `settings.cors_origins`; aquí solo se ajustaron los orígenes.

---

## Pasos reproducibles

### 1. Averiguar la IP de LAN

```powershell
Get-NetIPAddress -AddressFamily IPv4 |
  Where-Object { $_.IPAddress -notlike '127.*' -and $_.IPAddress -notlike '169.254.*' } |
  Select-Object IPAddress, InterfaceAlias
# → 192.168.100.20  (Wi-Fi)
```

### 2. Generar el certificado autofirmado con SAN

El **Subject Alternative Name (SAN)** es obligatorio: los navegadores y clientes
modernos ignoran el `CN` y exigen que el host/IP esté en el SAN.

Desde **Git Bash** (trae OpenSSL). `MSYS_NO_PATHCONV=1` evita que Git Bash convierta
el `-subj "/CN=..."` en una ruta de Windows:

```bash
mkdir -p certs
MSYS_NO_PATHCONV=1 openssl req -x509 -newkey rsa:2048 -nodes \
  -keyout certs/dev-key.pem \
  -out certs/dev-cert.pem \
  -days 825 \
  -subj "/CN=tracemoney-dev" \
  -addext "subjectAltName=DNS:localhost,IP:127.0.0.1,IP:192.168.100.20" \
  -addext "keyUsage=digitalSignature,keyEncipherment" \
  -addext "extendedKeyUsage=serverAuth"

# Verificar el SAN:
openssl x509 -in certs/dev-cert.pem -noout -ext subjectAltName
# X509v3 Subject Alternative Name:
#     DNS:localhost, IP Address:127.0.0.1, IP Address:192.168.100.20
```

> `-nodes` = llave sin passphrase (necesario para que Uvicorn arranque sin pedirla).
> `-days 825` es el máximo que aceptan navegadores como válido para certs de servidor.
> Al cambiar de IP de LAN hay que **regenerar** el certificado con el nuevo SAN.

### 3. Settings: rutas SSL y host/puerto configurables

`src/shared/infrastructure/settings.py`:

```python
class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    database_url: str = "postgresql+asyncpg://postgres:password@localhost:5432/tracemoney"
    environment: str = "development"
    cors_origins: list[str] = ["http://localhost:3000"]

    # Servidor / TLS
    host: str = "0.0.0.0"
    port: int = 8000
    ssl_certfile: str | None = None
    ssl_keyfile: str | None = None
```

### 4. `main.py`: pasar SSL a Uvicorn

```python
from src.web.app_factory import create_app
from src.shared.infrastructure.settings import settings

app = create_app()

if __name__ == "__main__":
    import uvicorn

    # TLS opcional: si ssl_certfile/ssl_keyfile están definidos en .env, sirve HTTPS;
    # si no, queda HTTP plano.
    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=True,
        ssl_certfile=settings.ssl_certfile,
        ssl_keyfile=settings.ssl_keyfile,
    )
```

### 5. `.env`: CORS + rutas de certificados

```dotenv
# CORS: orígenes del frontend permitidos (JSON). http/https x localhost/IP de LAN.
CORS_ORIGINS=["http://localhost:3000","https://localhost:3000","http://192.168.100.20:3000","https://192.168.100.20:3000"]

# TLS para Uvicorn (Opción B, sin Docker).
SSL_CERTFILE=certs/dev-cert.pem
SSL_KEYFILE=certs/dev-key.pem
```

Notas de CORS:
- El origen es el del **frontend** (quien hace fetch), no el del backend.
- Con `allow_credentials=True` **no** se permite el comodín `"*"`: hay que listar
  cada origen exacto (esquema + host + puerto). `http`≠`https`, `localhost`≠IP.
- pydantic-settings parsea `CORS_ORIGINS` como **JSON** (una sola línea).

### 6. `.gitignore`: no versionar llaves

```gitignore
# Certificados TLS de desarrollo (no versionar llaves privadas)
certs/
*.pem
```

---

## Arrancar

```bash
.venv\Scripts\activate

# Con la BD arriba (solo necesaria para endpoints que tocan datos):
docker compose up -d        # levanta únicamente Postgres
alembic upgrade head
python scripts/seed_categories.py

# Servir HTTPS en todas las interfaces:
python main.py
# equivalente explícito:
uvicorn main:app --host 0.0.0.0 --port 8000 \
  --ssl-certfile certs/dev-cert.pem --ssl-keyfile certs/dev-key.pem
```

---

## Verificación realizada

```bash
# Health sobre TLS (host local) → 200
curl -sk https://localhost:8000/health
# {"status":"ok","service":"tracemoney"}

# El certificado valida cuando se pasa como CA (sin -k) → TLS verify 0
curl -s --cacert certs/dev-cert.pem -w "HTTP %{http_code} | TLS %{ssl_verify_result}\n" \
  -o /dev/null https://localhost:8000/health
# HTTP 200 | TLS verify 0

# Acceso vía IP de LAN → 200
curl -sk https://192.168.100.20:8000/health

# Preflight CORS desde el frontend → devuelve allow-origin/credentials/methods
curl -sk -i -X OPTIONS https://192.168.100.20:8000/api/v1/expenses \
  -H "Origin: https://192.168.100.20:3000" \
  -H "Access-Control-Request-Method: GET"
# access-control-allow-origin: https://192.168.100.20:3000
# access-control-allow-credentials: true
# access-control-allow-methods: DELETE, GET, HEAD, OPTIONS, PATCH, POST, PUT
```

> Resultados confirmados en esta máquina. Sin `-k` y sin confiar en el certificado,
> `curl` lo rechaza (exit 60) — comportamiento esperado de un autofirmado: hay que
> confiar la CA (siguiente sección).

---

## Confiar el certificado en los clientes

Un autofirmado da advertencia "no seguro" hasta instalarlo como confiable.

- **Windows (host u otros equipos)**: doble clic en `certs/dev-cert.pem` →
  "Instalar certificado" → "Equipo local" → "Entidades de certificación raíz de
  confianza". O por PowerShell (admin):
  ```powershell
  Import-Certificate -FilePath .\certs\dev-cert.pem `
    -CertStoreLocation Cert:\LocalMachine\Root
  ```
- **Android/iOS**: transfiere `dev-cert.pem` e instálalo como certificado de CA en
  los ajustes de seguridad del dispositivo.

> Alternativa más cómoda si luego instalas **mkcert**: `mkcert -install` registra una
> CA local de confianza automáticamente y `mkcert localhost 127.0.0.1 192.168.100.20`
> genera certificados ya confiables en el equipo. Aquí se usó OpenSSL por no estar
> mkcert disponible.

---

## Firewall (acceso desde otros dispositivos)

Aunque Uvicorn escuche en `0.0.0.0`, Windows puede bloquear la entrada. Abre el
puerto (PowerShell **como administrador**) y marca la red como **"Privada"**:

```powershell
New-NetFirewallRule -DisplayName "TraceMoney API HTTPS" `
  -Direction Inbound -Protocol TCP -LocalPort 8000 -Action Allow
```

---

## Frontend

`frontend/.env.local` debe apuntar al backend HTTPS (variable `NEXT_PUBLIC_*`, se
incrusta en build → reinicia el dev server tras cambiarla):

```dotenv
NEXT_PUBLIC_API_URL=https://192.168.100.20:8000/api/v1
```

---

## Checklist

- [x] Certificado autofirmado con SAN (`localhost`, `127.0.0.1`, IP de LAN).
- [x] Uvicorn sirve HTTPS en `0.0.0.0:8000` vía settings/`.env`.
- [x] `CORS_ORIGINS` cubre `http/https` × `localhost/IP`.
- [x] `/health` y preflight CORS verificados sobre TLS.
- [x] Certificados ignorados por git.
- [ ] CA instalada como confiable en cada dispositivo cliente.
- [ ] Puerto 8000 abierto en el firewall / red "Privada".
- [ ] `NEXT_PUBLIC_API_URL` actualizado en el frontend.

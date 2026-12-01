# Guía de despliegue: Railway (Backend + PostgreSQL) y Vercel (Frontend)

## 1. Backend y PostgreSQL en Railway

1. Crea un proyecto nuevo en [Railway](https://railway.com) desde este repositorio de GitHub.
2. Agrega una base de datos **PostgreSQL** en el mismo proyecto (`+ New` → `Database` → `Add PostgreSQL`).
3. Configura el servicio del backend:
   - En **Settings → Source → Root Directory**, coloca `backend`.
   - Railway detectará automáticamente `backend/Dockerfile` y `backend/railway.json` (ejecuta `alembic upgrade head` al iniciar y expone `/api/health`).
4. En **Variables** del servicio backend, configura:
   - `DATABASE_URL`: `${{Postgres.DATABASE_URL}}` (el backend convierte automáticamente `postgresql://` a `postgresql+asyncpg://`).
   - `ADMIN_USER`: usuario administrador (ej. `admin`).
   - `ADMIN_PASSWORD`: contraseña segura para el panel `/admin`.
   - `CODIGO_LONGITUD`: `4` o `6`.
   - `CODIGO_CLAVE`: clave Fernet generada con:
     ```bash
     python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
     ```
   - `CORS_ORIGINS`: URL de tu frontend en Vercel (ej. `https://tu-app.vercel.app`). Una vez desplegado Vercel, actualiza esta variable si aún no conocías el dominio.
   - `CORS_ORIGIN_REGEX` (opcional, útil para preview deploys de Vercel): `https://.*\.vercel\.app`
5. En **Settings → Networking**, genera el dominio público de Railway (ej. `https://tu-backend.up.railway.app`) y verifica `https://tu-backend.up.railway.app/api/health`.

## 2. Frontend en Vercel

1. Importa el mismo repositorio en [Vercel](https://vercel.com).
2. Configura el proyecto:
   - **Root Directory**: `frontend`
   - **Framework Preset**: `Vite` (Build Command: `npm run build`, Output Directory: `dist`).
3. En **Environment Variables**, agrega:
   - `VITE_API_URL`: la URL pública del backend en Railway (ej. `https://tu-backend.up.railway.app`, sin barra final).
   - `VITE_CODIGO_LONGITUD`: `4` o `6` (debe coincidir con `CODIGO_LONGITUD` del backend).
4. Despliega el proyecto. `frontend/vercel.json` ya incluye el rewrite SPA para que `/admin` funcione al recargar o abrirse directamente.
5. Copia el dominio final de Vercel (ej. `https://tu-app.vercel.app`) y asegúrate de que esté en `CORS_ORIGINS` del backend en Railway.

## 3. Carga inicial de notas

1. Ingresa a `https://tu-app.vercel.app/admin` (o presiona `Ctrl + Alt + A` desde la pantalla principal).
2. Inicia sesión con `ADMIN_USER` y `ADMIN_PASSWORD`.
3. Sube el archivo Excel de notas (`NOTAS_20026_I (1).xlsx` o el archivo del ciclo actual) y descarga el CSV con los códigos generados.

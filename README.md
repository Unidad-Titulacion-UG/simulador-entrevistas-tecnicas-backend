# Simulador de Entrevistas Técnicas - Backend

API REST desarrollada con FastAPI para la simulación de entrevistas técnicas de programación.

## Tecnologías

- Python 3.13
- FastAPI
- SQLAlchemy y Alembic
- PostgreSQL
- JWT con PyJWT
- Gmail API para correos de verificación y recuperación

## Configuración

1. Copiar `.env.example` a `.env` y completar los valores.

```env
DATABASE_URL=postgresql+psycopg://usuario:contraseña@host:puerto/base
FRONTEND_URL=http://localhost:5173
JWT_SECRET_KEY=...
```

2. Instalar dependencias:

```sh
uv sync
```

3. Aplicar migraciones:

```sh
uv run alembic upgrade head
```

4. Ejecutar el servidor:

```sh
uv run uvicorn app.main:app --reload
```

La documentación interactiva está disponible en `http://localhost:8000/docs`.

## Endpoints principales

### Autenticación

- `POST /auth/login`
- `GET /auth/me`
- `POST /auth/verify-email`
- `POST /auth/forgot-password`
- `POST /auth/reset-password`

### Usuarios

- `POST /users` — registro público.
- `GET /users` — listado de usuarios, solo administrador.
- `GET /users/{user_id}` — detalle de usuario, solo administrador.
- `PATCH /users/{user_id}` — actualización de usuario, solo administrador.
- `DELETE /users/{user_id}` — eliminación lógica, solo administrador.

### Entrevistas

- `GET /interviews` — listado de entrevistas, solo administrador.
- `POST /interviews` — creación de entrevista, solo administrador.
- `GET /interviews/{interview_id}` — detalle de entrevista, solo administrador.
- `PATCH /interviews/{interview_id}` — actualización de entrevista, solo administrador.
- `DELETE /interviews/{interview_id}` — eliminación lógica, solo administrador.

## Mensajes e idioma

La API devuelve mensajes específicos de negocio en `detail` (y un `code` estable) para guiar al usuario. El idioma se selecciona con la cabecera `Accept-Language` (`es` por defecto, `en` disponible):

```http
Accept-Language: en
```

Ejemplo de respuesta de error:

```json
{
  "detail": "The username is already registered. Choose a different username.",
  "code": "USER_USERNAME_EXISTS"
}
```

El registro exitoso (`POST /users`) devuelve `message`, `code` y `user`. Si el correo de verificación no puede enviarse, la cuenta se crea igualmente y `code` es `USER_CREATED_EMAIL_PENDING` para que el frontend informe al usuario sin bloquear el registro.

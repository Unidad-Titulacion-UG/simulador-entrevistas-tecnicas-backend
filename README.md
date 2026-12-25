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

El registro exitoso (`POST /users`) devuelve `message` y `code` para la creación de la cuenta, `email_sent`, `email_message` y `email_code` para el resultado del envío del correo, y `user`. Si el correo no puede enviarse, la cuenta se crea igualmente y `email_code` es `USER_VERIFICATION_EMAIL_FAILED`.

Cuando un usuario con correo sin verificar intenta iniciar sesión (`POST /auth/login`), el backend reenvía un correo de verificación nuevo y responde `401` sin token de acceso: `AUTH_EMAIL_NOT_VERIFIED_RESENT` si el envío salió bien o `AUTH_EMAIL_NOT_VERIFIED_RESEND_FAILED` si volvió a fallar (ambos incluyen `email_sent`). El acceso solo se habilita tras confirmar el correo en `/verify-email`.

## Configuración de Gmail para despliegue

El envío de correos usa **OAuth Web en Production** con un `refresh_token` guardado como secreto, de modo que el backend renueva el `access_token` automáticamente sin intervención manual ni archivos de credenciales en el servidor.

1. En Google Cloud Console:
   - Publicar la pantalla de consentimiento OAuth en **Production** con el scope `https://www.googleapis.com/auth/gmail.send`.
   - Crear un **Client ID de tipo "Aplicación web"** y registrar `http://localhost:8080` como URI de redirección autorizada.
2. Completar `GMAIL_CLIENT_ID`, `GMAIL_CLIENT_SECRET`, `GMAIL_SENDER` y `GMAIL_SENDER_NAME` en `.env` (o en el gestor de secretos de la plataforma).
3. Obtener el `GMAIL_REFRESH_TOKEN` **una sola vez** con [Google OAuth 2.0 Playground](https://developers.google.com/oauthplayground):
   - En *Settings*, activar *Use your own OAuth credentials* y cargar el Client ID y Client Secret del paso 1.
   - Seleccionar el scope `https://www.googleapis.com/auth/gmail.send` y autorizar con **Access type: Offline** y **Prompt: Consent** (o agregar `access_type=offline&prompt=consent` a la URL de autorización).
   - En *Exchange authorization code for tokens*, copiar el `Refresh token` resultante y guardarlo como `GMAIL_REFRESH_TOKEN` en los secretos del backend.
4. En producción configurar también `FRONTEND_URL` con la URL desplegada del frontend (se usa en CORS y en los enlaces de correo).

No se requieren archivos de credenciales ni scripts en el repositorio; `credentials/` está en `.gitignore`. Si `GMAIL_REFRESH_TOKEN` no está configurado o fue revocado, el envío falla de forma controlada sin interrumpir el registro ni el reenvío.

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from scalar_fastapi import get_scalar_api_reference

from app.api.router import router
from app.core.config import settings
from app.core.i18n import get_locale
from app.core.messages import (
    INTERNAL_ERROR,
    VALIDATION_ERROR,
    AppError,
    describe_validation_errors,
)

app = FastAPI(
    title=settings.APP_NAME,
    description=settings.APP_DESCRIPTION,
    version=settings.APP_VERSION,
    docs_url=None,
    redoc_url=None,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(AppError)
def handle_app_error(request, exc: AppError):
    locale = get_locale(request)
    return JSONResponse(
        status_code=exc.message.status_code,
        content={
            "detail": exc.message.text(locale),
            "code": exc.message.code,
            **exc.extra,
        },
        headers={"WWW-Authenticate": "Bearer"} if exc.message.status_code == 401 else None,
    )


@app.exception_handler(RequestValidationError)
def handle_validation_error(request, exc: RequestValidationError):
    locale = get_locale(request)
    field_messages = describe_validation_errors(exc.errors(), locale)
    return JSONResponse(
        status_code=VALIDATION_ERROR.status_code,
        content={
            "detail": " ".join(field_messages) or VALIDATION_ERROR.text(locale),
            "code": VALIDATION_ERROR.code,
            "errors": [{"msg": msg} for msg in field_messages],
        },
    )


@app.exception_handler(Exception)
def handle_unexpected_error(request, exc: Exception):
    locale = get_locale(request)
    headers = {"Vary": "Origin"}
    origin = request.headers.get("origin")
    if origin == settings.FRONTEND_URL:
        headers["Access-Control-Allow-Origin"] = origin
        headers["Access-Control-Allow-Credentials"] = "true"
    return JSONResponse(
        status_code=INTERNAL_ERROR.status_code,
        content={"detail": INTERNAL_ERROR.text(locale), "code": INTERNAL_ERROR.code},
        headers=headers,
    )


app.include_router(router)


@app.get("/docs", include_in_schema=False)
def scalar_html():
    return get_scalar_api_reference(
        openapi_url=app.openapi_url,
        title=f"{settings.APP_NAME} - Documentación de la API",
    )

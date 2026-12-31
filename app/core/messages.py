from dataclasses import dataclass


@dataclass(frozen=True)
class Message:
    code: str
    status_code: int
    es: str
    en: str

    def text(self, locale: str) -> str:
        return self.en if locale == "en" else self.es


class AppError(Exception):
    def __init__(self, message: Message, extra: dict | None = None):
        self.message = message
        self.extra = extra or {}
        super().__init__(message.code)


# Users
USER_USERNAME_EXISTS = Message(
    code="USER_USERNAME_EXISTS",
    status_code=409,
    es="El nombre de usuario ya está registrado. Elige otro nombre de usuario.",
    en="The username is already registered. Choose a different username.",
)
USER_EMAIL_EXISTS = Message(
    code="USER_EMAIL_EXISTS",
    status_code=409,
    es="El correo electrónico ya está registrado. Inicia sesión o usa otro correo.",
    en="The email address is already registered. Sign in or use a different email.",
)
USER_NOT_FOUND = Message(
    code="USER_NOT_FOUND",
    status_code=404,
    es="No se encontró el usuario solicitado.",
    en="The requested user was not found.",
)
USER_CANNOT_DISABLE_SELF = Message(
    code="USER_CANNOT_DISABLE_SELF",
    status_code=400,
    es="No puedes deshabilitar tu propia cuenta.",
    en="You cannot disable your own account.",
)
USER_CANNOT_DELETE_SELF = Message(
    code="USER_CANNOT_DELETE_SELF",
    status_code=400,
    es="No puedes eliminar tu propia cuenta.",
    en="You cannot delete your own account.",
)
USER_CANNOT_CHANGE_OWN_ROLE = Message(
    code="USER_CANNOT_CHANGE_OWN_ROLE",
    status_code=400,
    es="No puedes cambiar el rol de tu propia cuenta.",
    en="You cannot change your own account role.",
)
USER_LAST_ACTIVE_ADMIN_REQUIRED = Message(
    code="USER_LAST_ACTIVE_ADMIN_REQUIRED",
    status_code=400,
    es="No se puede deshabilitar o eliminar la única cuenta de administrador activa.",
    en="The only active administrator account cannot be disabled or deleted.",
)
USER_DELETED = Message(
    code="USER_DELETED",
    status_code=200,
    es="Usuario eliminado correctamente.",
    en="User deleted successfully.",
)
USER_RESTORED = Message(
    code="USER_RESTORED",
    status_code=200,
    es="Usuario restaurado correctamente.",
    en="User restored successfully.",
)
USER_CREATED = Message(
    code="USER_CREATED",
    status_code=201,
    es="Cuenta creada correctamente.",
    en="Account created successfully.",
)
USER_VERIFICATION_EMAIL_SENT = Message(
    code="USER_VERIFICATION_EMAIL_SENT",
    status_code=200,
    es="Te enviamos un correo de verificación. Revisa tu bandeja de entrada y la carpeta de spam.",
    en="We sent you a verification email. Check your inbox and spam folder.",
)
USER_VERIFICATION_EMAIL_FAILED = Message(
    code="USER_VERIFICATION_EMAIL_FAILED",
    status_code=200,
    es="No se pudo enviar el correo de verificación en este momento. Al intentar iniciar sesión te enviaremos uno nuevo.",
    en="The verification email could not be sent right now. We will send a new one when you try to sign in.",
)

# Auth
AUTH_INVALID_CREDENTIALS = Message(
    code="AUTH_INVALID_CREDENTIALS",
    status_code=401,
    es="Usuario/correo o contraseña incorrectos. Verifica tus datos e inténtalo de nuevo.",
    en="Incorrect username/email or password. Check your details and try again.",
)
AUTH_EMAIL_NOT_VERIFIED_RESENT = Message(
    code="AUTH_EMAIL_NOT_VERIFIED_RESENT",
    status_code=401,
    es="Tu correo aún no está verificado. Te enviamos un nuevo correo de verificación; revisa tu bandeja de entrada y la carpeta de spam para activar tu cuenta.",
    en="Your email is not verified yet. We sent you a new verification email; check your inbox and spam folder to activate your account.",
)
AUTH_EMAIL_NOT_VERIFIED_RESEND_FAILED = Message(
    code="AUTH_EMAIL_NOT_VERIFIED_RESEND_FAILED",
    status_code=401,
    es="Tu correo aún no está verificado y no pudimos reenviar el correo en este momento. Intenta iniciar sesión de nuevo más tarde o contacta al administrador.",
    en="Your email is not verified yet and we could not resend the verification email right now. Try signing in again later or contact an administrator.",
)
AUTH_TOKEN_INVALID = Message(
    code="AUTH_TOKEN_INVALID",
    status_code=401,
    es="Tu sesión no es válida o ha expirado. Inicia sesión de nuevo.",
    en="Your session is invalid or has expired. Sign in again.",
)
AUTH_USER_NOT_FOUND = Message(
    code="AUTH_USER_NOT_FOUND",
    status_code=401,
    es="No se encontró una cuenta asociada a esta sesión. Inicia sesión de nuevo.",
    en="No account was found for this session. Sign in again.",
)
AUTH_FORBIDDEN = Message(
    code="AUTH_FORBIDDEN",
    status_code=403,
    es="No tienes permisos para realizar esta acción.",
    en="You do not have permission to perform this action.",
)
EMAIL_VERIFIED = Message(
    code="EMAIL_VERIFIED",
    status_code=200,
    es="Correo electrónico confirmado correctamente. Ya puedes iniciar sesión.",
    en="Email confirmed successfully. You can now sign in.",
)
EMAIL_ALREADY_VERIFIED = Message(
    code="EMAIL_ALREADY_VERIFIED",
    status_code=409,
    es="Este correo electrónico ya fue confirmado. Puedes iniciar sesión.",
    en="This email address has already been confirmed. You can sign in.",
)
EMAIL_VERIFICATION_INVALID = Message(
    code="EMAIL_VERIFICATION_INVALID",
    status_code=400,
    es="El enlace de verificación no es válido o ha expirado. Solicita un nuevo registro o contacto de soporte.",
    en="The verification link is invalid or has expired. Request a new registration or contact support.",
)
PASSWORD_RESET_REQUESTED = Message(
    code="PASSWORD_RESET_REQUESTED",
    status_code=200,
    es="Si el correo está registrado y verificado, recibirás instrucciones para restablecer tu contraseña.",
    en="If the email is registered and verified, you will receive instructions to reset your password.",
)
PASSWORD_RESET_SUCCESS = Message(
    code="PASSWORD_RESET_SUCCESS",
    status_code=200,
    es="Contraseña actualizada correctamente. Ya puedes iniciar sesión con tu nueva contraseña.",
    en="Password updated successfully. You can now sign in with your new password.",
)
PASSWORD_RESET_INVALID = Message(
    code="PASSWORD_RESET_INVALID",
    status_code=400,
    es="El enlace de restablecimiento no es válido, ya fue usado o ha expirado. Solicita uno nuevo.",
    en="The reset link is invalid, already used, or has expired. Request a new one.",
)
PASSWORD_RESET_SAME = Message(
    code="PASSWORD_RESET_SAME",
    status_code=400,
    es="La nueva contraseña debe ser diferente a la contraseña actual.",
    en="The new password must be different from the current password.",
)

# Questions
QUESTION_NOT_FOUND = Message(
    code="QUESTION_NOT_FOUND",
    status_code=404,
    es="No se encontró la pregunta solicitada.",
    en="The requested question was not found.",
)
QUESTION_CREATED = Message(
    code="QUESTION_CREATED",
    status_code=201,
    es="Pregunta creada correctamente en estado Borrador.",
    en="Question created successfully as a draft.",
)
QUESTION_UPDATED = Message(
    code="QUESTION_UPDATED",
    status_code=200,
    es="Pregunta actualizada correctamente.",
    en="Question updated successfully.",
)
QUESTION_DUPLICATED = Message(
    code="QUESTION_DUPLICATED",
    status_code=201,
    es="Pregunta duplicada correctamente en estado Borrador.",
    en="Question duplicated successfully as a draft.",
)
QUESTION_PUBLISHED = Message(
    code="QUESTION_PUBLISHED",
    status_code=200,
    es="Pregunta publicada correctamente.",
    en="Question published successfully.",
)
QUESTION_DEACTIVATED = Message(
    code="QUESTION_DEACTIVATED",
    status_code=200,
    es="Pregunta desactivada correctamente.",
    en="Question deactivated successfully.",
)
QUESTION_DELETED = Message(
    code="QUESTION_DELETED",
    status_code=200,
    es="Pregunta eliminada correctamente.",
    en="Question deleted successfully.",
)
QUESTION_RESTORED = Message(
    code="QUESTION_RESTORED",
    status_code=200,
    es="Pregunta restaurada correctamente.",
    en="Question restored successfully.",
)
QUESTION_INVALID_STATUS = Message(
    code="QUESTION_INVALID_STATUS",
    status_code=400,
    es="El estado de la pregunta no es válido.",
    en="The question status is not valid.",
)
QUESTION_NOT_PUBLISHABLE = Message(
    code="QUESTION_NOT_PUBLISHABLE",
    status_code=400,
    es="La pregunta no cumple con los requisitos obligatorios para publicarse. Completa el título, el enunciado, la explicación, el tiempo límite y el puntaje total.",
    en="The question does not meet the required fields to be published. Complete the title, statement, explanation, time limit, and total score.",
)
QUESTION_INVALID_CONFIGURATION = Message(
    code="QUESTION_INVALID_CONFIGURATION",
    status_code=400,
    es="La configuración de la pregunta no es válida para su tipo. Revisa las opciones, las respuestas correctas y la distribución del puntaje.",
    en="The question configuration is not valid for its type. Check the options, the correct answers, and the score distribution.",
)

VALIDATION_ERROR = Message(
    code="VALIDATION_ERROR",
    status_code=400,
    es="Los datos enviados no son válidos. Revisa la información e inténtalo de nuevo.",
    en="The submitted data is not valid. Check the information and try again.",
)
INTERNAL_ERROR = Message(
    code="INTERNAL_ERROR",
    status_code=500,
    es="Ocurrió un error interno. Inténtalo de nuevo más tarde.",
    en="An internal error occurred. Please try again later.",
)

FIELD_NAMES = {
    "es": {
        "name": "nombre",
        "last_name": "apellido",
        "username": "nombre de usuario",
        "email": "correo electrónico",
        "password": "contraseña",
        "current_password": "contraseña actual",
        "new_password": "nueva contraseña",
        "token": "enlace",
        "title": "título",
        "statement": "enunciado",
        "area": "área",
        "difficulty": "nivel de dificultad",
        "question_type": "tipo de pregunta",
        "time_limit_seconds": "tiempo límite",
        "total_score": "puntaje total",
        "explanation": "explicación",
        "configuration": "configuración",
    },
    "en": {
        "name": "name",
        "last_name": "last name",
        "username": "username",
        "email": "email",
        "password": "password",
        "current_password": "current password",
        "new_password": "new password",
        "token": "link",
        "title": "title",
        "statement": "statement",
        "area": "area",
        "difficulty": "difficulty level",
        "question_type": "question type",
        "time_limit_seconds": "time limit",
        "total_score": "total score",
        "explanation": "explanation",
        "configuration": "configuration",
    },
}

FIELD_LIMITS = {
    "name": (1, 100),
    "last_name": (1, 100),
    "username": (3, 50),
    "email": (1, 255),
    "password": (8, 128),
    "current_password": (8, 128),
    "new_password": (8, 128),
    "title": (1, 200),
}


def describe_validation_errors(errors: list[dict], locale: str) -> list[str]:
    messages: list[str] = []
    for error in errors:
        loc = [part for part in error.get("loc", []) if part != "body"]
        field_key = str(loc[-1]) if loc and isinstance(loc[-1], str) else ""
        field = FIELD_NAMES.get(locale, FIELD_NAMES["es"]).get(field_key, field_key)
        err_type = error.get("type", "")
        ctx = error.get("ctx") or {}

        if err_type == "missing":
            messages.append(
                f"El campo {field} es obligatorio." if locale == "es" else f"The {field} field is required."
            )
        elif err_type in {"string_too_short", "string_too_long"} and field_key in FIELD_LIMITS:
            min_len, max_len = FIELD_LIMITS[field_key]
            if err_type == "string_too_short":
                messages.append(
                    f"El campo {field} debe tener al menos {min_len} caracteres."
                    if locale == "es"
                    else f"The {field} field must be at least {min_len} characters long."
                )
            else:
                messages.append(
                    f"El campo {field} no puede superar los {max_len} caracteres."
                    if locale == "es"
                    else f"The {field} field cannot exceed {max_len} characters."
                )
        elif err_type == "value_error" and "email" in str(ctx.get("reason", "")).lower():
            messages.append(
                "Ingresa un correo electrónico válido."
                if locale == "es"
                else "Enter a valid email address."
            )
        elif err_type == "value_error" and "password_weak" in str(error.get("msg", "")):
            messages.append(
                "La contraseña debe tener al menos 8 caracteres, una mayúscula, una minúscula, un número y un carácter especial (!@#$%^&*)."
                if locale == "es"
                else "Password must have at least 8 characters, one uppercase letter, one lowercase letter, one number, and one special character (!@#$%^&*)."
            )
        elif err_type == "value_error" and "question_area_invalid" in str(error.get("msg", "")):
            messages.append("El área seleccionada no es válida." if locale == "es" else "The selected area is not valid.")
        elif err_type == "value_error" and "question_difficulty_invalid" in str(error.get("msg", "")):
            messages.append("El nivel de dificultad seleccionado no es válido." if locale == "es" else "The selected difficulty level is not valid.")
        elif err_type == "value_error" and "question_type_invalid" in str(error.get("msg", "")):
            messages.append("El tipo de pregunta seleccionado no es válido." if locale == "es" else "The selected question type is not valid.")
        elif err_type in {"greater_than", "greater_than_equal"}:
            limit = ctx.get("gt", ctx.get("ge", 0))
            if locale == "es":
                messages.append(
                    f"El campo {field} debe ser mayor que {limit}."
                    if err_type == "greater_than"
                    else f"El campo {field} debe ser mayor o igual a {limit}."
                )
            else:
                messages.append(
                    f"The {field} field must be greater than {limit}."
                    if err_type == "greater_than"
                    else f"The {field} field must be greater than or equal to {limit}."
                )
        else:
            messages.append(
                f"El campo {field} no es válido." if locale == "es" else f"The {field} field is not valid."
            )
    return list(dict.fromkeys(messages))

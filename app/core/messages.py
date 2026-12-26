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
AUTH_TOKEN_INVALID = Message(
    code="AUTH_TOKEN_INVALID",
    status_code=401,
    es="Tu sesión ha expirado o no es válida. Inicia sesión de nuevo para continuar.",
    en="Your session has expired or is invalid. Sign in again to continue.",
)
AUTH_USER_NOT_FOUND = Message(
    code="AUTH_USER_NOT_FOUND",
    status_code=401,
    es="No encontramos la cuenta asociada a tu sesión. Inicia sesión de nuevo o crea una cuenta.",
    en="We could not find the account linked to your session. Sign in again or create an account.",
)
AUTH_FORBIDDEN = Message(
    code="AUTH_FORBIDDEN",
    status_code=403,
    es="No tienes permisos para realizar esta acción. Si crees que es un error, contacta al administrador.",
    en="You do not have permission to perform this action. If you think this is a mistake, contact an administrator.",
)

# Generic
INTERNAL_ERROR = Message(
    code="INTERNAL_ERROR",
    status_code=500,
    es="Ocurrió un error interno. Inténtalo de nuevo en unos momentos.",
    en="An internal error occurred. Please try again in a moment.",
)
VALIDATION_ERROR = Message(
    code="VALIDATION_ERROR",
    status_code=422,
    es="Revisa los datos del formulario y corrige los campos indicados.",
    en="Review the form details and correct the indicated fields.",
)

FIELD_LABELS = {
    "name": ("Nombre", "Name"),
    "last_name": ("Apellidos", "Last name"),
    "username": ("Nombre de usuario", "Username"),
    "email": ("Correo electrónico", "Email address"),
    "password": ("Contraseña", "Password"),
    "new_password": ("Nueva contraseña", "New password"),
    "token": ("Enlace", "Link"),
    "role": ("Rol", "Role"),
}


def describe_validation_errors(errors: list[dict], locale: str) -> list[str]:
    messages: list[str] = []

    for error in errors:
        field = error.get("loc", ("body",))[-1]
        field_key = str(field)
        label = FIELD_LABELS.get(field_key, (field_key, field_key))[0 if locale == "es" else 1]
        error_type = error.get("type", "")
        ctx = error.get("ctx", {})

        if error_type == "missing":
            text = (
                f"El campo {label} es obligatorio."
                if locale == "es"
                else f"{label} is required."
            )
        elif error_type == "string_too_short":
            limit = ctx.get("min_length", 1)
            noun = "carácter" if locale == "es" and limit == 1 else "caracteres"
            char_word = "character" if locale == "en" and limit == 1 else "characters"
            if field_key in {"password", "new_password"}:
                text = (
                    f"La contraseña debe tener al menos {limit} {noun}."
                    if locale == "es"
                    else f"The password must be at least {limit} {char_word} long."
                )
            else:
                text = (
                    f"{label} debe tener al menos {limit} {noun}."
                    if locale == "es"
                    else f"{label} must be at least {limit} {char_word} long."
                )
        elif error_type == "string_too_long":
            limit = ctx.get("max_length", 1)
            noun = "carácter" if locale == "es" and limit == 1 else "caracteres"
            char_word = "character" if locale == "en" and limit == 1 else "characters"
            text = (
                f"{label} no debe superar {limit} {noun}."
                if locale == "es"
                else f"{label} must be at most {limit} {char_word} long."
            )
        elif error_type == "value_error" and field_key in {"password", "new_password"}:
            text = (
                "La contraseña debe tener al menos 8 caracteres, una mayúscula, una minúscula, un número y un carácter especial (!@#$%^&*)."
                if locale == "es"
                else "The password must be at least 8 characters long and include an uppercase letter, a lowercase letter, a number, and a special character (!@#$%^&*)."
            )
        elif error_type == "value_error" and field_key == "email":
            text = (
                "Ingresa un correo electrónico válido (por ejemplo, nombre@dominio.com)."
                if locale == "es"
                else "Enter a valid email address (for example, name@example.com)."
            )
        else:
            text = (
                f"El valor de {label} no es válido."
                if locale == "es"
                else f"The value for {label} is invalid."
            )

        if text not in messages:
            messages.append(text)

    return messages

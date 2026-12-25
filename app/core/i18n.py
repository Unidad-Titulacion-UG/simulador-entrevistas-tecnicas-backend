from fastapi import Request


SUPPORTED_LOCALES = {"es", "en"}
DEFAULT_LOCALE = "es"


def get_locale(request: Request) -> str:
    header = request.headers.get("accept-language", "")
    value = header.split(",")[0].split("-")[0].strip().lower()
    if value in SUPPORTED_LOCALES:
        return value
    return DEFAULT_LOCALE

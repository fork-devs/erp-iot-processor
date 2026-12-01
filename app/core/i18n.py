"""Lightweight Accept-Language i18n helper for FastAPI RFC 9457 error responses."""

from typing import Dict, Optional, Tuple

SUPPORTED_LOCALES = ("en", "es")
DEFAULT_LOCALE = "en"

_STATUS_TITLES: Dict[str, Dict[int, str]] = {
    "en": {
        400: "Bad Request",
        401: "Unauthorized",
        403: "Forbidden",
        404: "Not Found",
        409: "Conflict",
        422: "Unprocessable Entity",
        500: "Internal Server Error",
        503: "Service Unavailable",
    },
    "es": {
        400: "Solicitud Invalida",
        401: "No Autorizado",
        403: "Acceso Denegado",
        404: "Recurso No Encontrado",
        409: "Conflicto",
        422: "Entidad No Procesable",
        500: "Error Interno del Servidor",
        503: "Servicio No Disponible",
    },
}

_MESSAGES: Dict[str, Dict[str, str]] = {
    "en": {
        "error.http.default_title": "HTTP Error",
        "error.validation.detail": "Request validation failed",
        "error.internal.detail": "An unexpected error occurred while processing the request",
    },
    "es": {
        "error.http.default_title": "Error HTTP",
        "error.validation.detail": "Error de validacion en la solicitud",
        "error.internal.detail": "Ocurrio un error inesperado al procesar la solicitud",
    },
}

_DETAIL_TRANSLATIONS_ES: Dict[str, str] = {
    "Missing or invalid Bearer Authorization header": "Falta el encabezado Authorization Bearer o es invalido",
    "Missing or invalid Bearer authentication token": "Falta el token de autenticacion Bearer o es invalido",
    "Missing Bearer authentication token": "Falta el token de autenticacion Bearer",
    "Invalid or expired authentication token": "Token de autenticacion invalido o expirado",
    "Unable to verify authentication token": "No se pudo verificar el token de autenticacion",
    "Invalid token type for API access": "Tipo de token invalido para acceso a la API",
    "Invalid authentication token claims": "Claims del token de autenticacion invalidos",
    "Nil tenant UUID is not permitted": "No se permite un UUID de taller nulo",
    "Invalid X-Tenant-ID header: must be a valid UUID": "Encabezado X-Tenant-ID invalido: debe ser un UUID valido",
    "X-Tenant-ID header does not match authenticated token tenant": "El encabezado X-Tenant-ID no coincide con el taller del token autenticado",
    "TimescaleDB repository is unavailable": "El repositorio TimescaleDB no esta disponible",
    "MongoDB repository is unavailable": "El repositorio MongoDB no esta disponible",
    "Failed to query telemetry snapshots": "Error al consultar instantaneas de telemetria",
    "Failed to query latest telemetry snapshot": "Error al consultar la ultima instantanea de telemetria",
    "Failed to query device telemetry snapshots": "Error al consultar instantaneas de telemetria del dispositivo",
    "Failed to query registration telemetry snapshots": "Error al consultar instantaneas de telemetria del registro",
    "Failed to query registration DTC alerts": "Error al consultar alertas DTC del registro",
    "Vehicle diagnostics not found": "Diagnostico del vehiculo no encontrado",
    "Request validation failed": "Error de validacion en la solicitud",
    "An unexpected error occurred while processing the request": "Ocurrio un error inesperado al procesar la solicitud",
}


def resolve_locale(accept_language: Optional[str]) -> str:
    """Resolve the best supported locale ('en' or 'es') from an Accept-Language header."""
    if not accept_language:
        return DEFAULT_LOCALE
    candidates = []
    for index, raw_part in enumerate(accept_language.split(",")):
        part = raw_part.strip()
        if not part:
            continue
        lang = part.split(";")[0].strip().lower()
        q = 1.0
        for param in part.split(";")[1:]:
            param = param.strip().lower()
            if param.startswith("q="):
                try:
                    q = float(param[2:])
                except ValueError:
                    q = 0.0
        base = lang.split("-")[0]
        if base in SUPPORTED_LOCALES:
            candidates.append((-q, index, base))
    if not candidates:
        return DEFAULT_LOCALE
    candidates.sort()
    return candidates[0][2]


def translate(key: str, locale: str, default: Optional[str] = None) -> str:
    """Return localized string for key, falling back to English or default."""
    loc = locale if locale in SUPPORTED_LOCALES else DEFAULT_LOCALE
    return _MESSAGES.get(loc, {}).get(key) or _MESSAGES[DEFAULT_LOCALE].get(key) or default or key


def localize_http_error(status_code: int, detail: str, locale: str) -> Tuple[str, str]:
    """Return localized (title, detail) for an HTTPException."""
    loc = locale if locale in SUPPORTED_LOCALES else DEFAULT_LOCALE
    title = _STATUS_TITLES.get(loc, {}).get(status_code) or translate("error.http.default_title", loc)
    if loc == "es":
        if detail in _DETAIL_TRANSLATIONS_ES:
            localized_detail = _DETAIL_TRANSLATIONS_ES[detail]
        elif detail.startswith("Diagnostic twin for vehicle ") and detail.endswith(" not found"):
            vid = detail[len("Diagnostic twin for vehicle "):-len(" not found")]
            localized_detail = f"Gemelo diagnostico para el vehiculo {vid} no encontrado"
        elif detail.startswith("No telemetry snapshot found for device "):
            did = detail[len("No telemetry snapshot found for device "):]
            localized_detail = f"No se encontro instantanea de telemetria para el dispositivo {did}"
        else:
            localized_detail = detail
    else:
        localized_detail = detail
    return title, localized_detail

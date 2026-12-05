from pathlib import Path


COMMON_WORDS = {
    "es": {"contraseña", "contrasena", "clave", "bienvenido", "hola", "español"},
    "pt_BR": {"senha", "senha123", "bemvindo", "bemvindo123", "olá", "ola"},
    "en": {"password", "password1", "admin", "welcome", "qwerty", "letmein"},
}


def has_sequential_pattern(value):
    lowered = value.lower()
    sequences = (
        "0123", "1234", "2345", "3456", "4567", "5678", "6789",
        "abcd", "bcde", "cdef", "defg", "efgh", "qwerty", "asdf",
    )
    return any(sequence in lowered for sequence in sequences)


def has_repetition(value):
    lowered = value.lower()
    return any(lowered[i] == lowered[i + 1] == lowered[i + 2]
               for i in range(len(lowered) - 2))


def has_year_or_date(value):
    import re
    return bool(re.search(r"(?:19|20)\d{2}", value))


def is_common_password(value, lang):
    normalized = value.lower().replace(" ", "")
    if normalized in COMMON_WORDS.get(lang, COMMON_WORDS["en"]):
        return True
    path = Path(__file__).parent.parent / "data" / "common_passwords" / f"{lang}.txt"
    if not path.exists():
        return False
    with path.open("r", encoding="utf-8") as handle:
        return normalized in {line.strip().lower() for line in handle if line.strip()}


def password_warnings(value, lang):
    warnings = []
    if is_common_password(value, lang):
        warnings.append("common_password")
    if has_sequential_pattern(value):
        warnings.append("sequence")
    if has_repetition(value):
        warnings.append("repetition")
    if has_year_or_date(value):
        warnings.append("date")
    return warnings

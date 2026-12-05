import math
import secrets
import string
from pathlib import Path

from core.patterns import password_warnings
from core.strength import strength_result
from core.crack_time import crack_times


CHARSETS = {
    "upper": "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
    "lower": "abcdefghijklmnopqrstuvwxyz",
    "digits": "0123456789",
    "symbols": "!@#$%^&*()-_=+[]{};:,.?",
}
AMBIGUOUS = set("O0l1I|`'")


class GenerationError(ValueError):
    pass


def validate_int(data, key, minimum, maximum, default):
    value = data.get(key, default)
    if isinstance(value, bool) or not isinstance(value, int):
        raise GenerationError(f"{key} must be an integer")
    if value < minimum or value > maximum:
        raise GenerationError(f"{key} must be between {minimum} and {maximum}")
    return value


def load_words(lang):
    path = Path(__file__).parent.parent / "data" / "wordlists" / f"{lang}.txt"
    words = path.read_text(encoding="utf-8").splitlines()
    if len(words) < 7776:
        raise GenerationError("Word list is incomplete")
    return words[:7776]


def random_sample(alphabet, length):
    return "".join(secrets.choice(alphabet) for _ in range(length))


def generate_random(length, charset, exclude_ambiguous):
    parts = []
    pool = ""
    for key, enabled in charset.items():
        if not enabled:
            continue
        alphabet = CHARSETS[key]
        if exclude_ambiguous:
            alphabet = "".join(c for c in alphabet if c not in AMBIGUOUS)
        if not alphabet:
            continue
        pool += alphabet
        parts.append(alphabet)
    if not pool:
        raise GenerationError("Select at least one character type")
    for alphabet in parts:
        if length < len(parts):
            raise GenerationError("Length is too short for selected character types")
    characters = [random_sample(alphabet, 1) for alphabet in parts]
    characters.extend(random_sample(pool, length - len(parts)))
    secrets.SystemRandom().shuffle(characters)
    return "".join(characters)


def generate_passphrase(length, lang):
    words = load_words(lang)
    word_count = max(5, min(length // 3, 12))
    selected = [secrets.choice(words) for _ in range(word_count)]
    separator = "-"
    return separator.join(selected), word_count * math.log2(7776)


def generate_pronunciable(length):
    consonants = "bcdfghjklmnprstvz"
    vowels = "aeiou"
    chars = []
    for index in range(length):
        if index % 2:
            chars.append(secrets.choice(consonants))
        else:
            chars.append(secrets.choice(vowels))
    if length >= 12:
        chars[-1] = secrets.choice("0123456789")
        chars[-2] = secrets.choice("!@#$%")
    return "".join(chars), length * math.log2(20)


def generate_pin(length):
    return random_sample("0123456789", length), length * math.log2(10)


def generate_passwords(data, lang):
    count = validate_int(data, "count", 1, 50, 5)
    length = validate_int(data, "length", 8, 64, 16)
    method = data.get("method", "automatico")
    if method not in ("aleatoria", "frase", "pronunciable", "pin", "automatico"):
        raise GenerationError("Invalid method")

    charset = data.get("charset")
    if not isinstance(charset, dict):
        charset = {"upper": True, "lower": True, "digits": True, "symbols": True}
    charset = {key: bool(charset.get(key, False)) for key in CHARSETS}
    exclude = bool(data.get("exclude_ambiguous", False))

    selected_count = sum(charset.values())
    if selected_count == 0 and method not in ("pin", "frase", "pronunciable"):
        raise GenerationError("Select at least one character type")

    results = []
    used_values = set()
    for index in range(count):
        actual_method = method
        entropy = None
        if method == "automatico":
            actual_method = "aleatoria"
        value = None
        for _ in range(20):
            if actual_method == "aleatoria":
                value = generate_random(length, charset, exclude)
                pool = 0
                for key, enabled in charset.items():
                    if enabled:
                        alphabet = CHARSETS[key]
                        if exclude:
                            alphabet = "".join(c for c in alphabet if c not in AMBIGUOUS)
                        pool += len(alphabet)
                entropy = length * math.log2(pool)
            elif actual_method == "frase":
                value, entropy = generate_passphrase(length, lang)
            elif actual_method == "pronunciable":
                value, entropy = generate_pronunciable(length)
            else:
                value, entropy = generate_pin(length)
            warnings = password_warnings(value, lang)
            if value not in used_values and not (method == "automatico" and warnings):
                break
        used_values.add(value)

        warnings = password_warnings(value, lang)
        metric = strength_result(value, entropy, lang)
        metric["warnings"] = warnings
        results.append({
            "value": value,
            "method": actual_method,
            "entropy_bits": metric["entropy_bits"],
            "effective_entropy": metric["effective_entropy"],
            "strength": metric["strength"],
            "crack_time": crack_times(metric["effective_entropy"], lang),
            "warnings": warnings,
        })
    return results

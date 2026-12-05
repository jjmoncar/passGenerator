from core.patterns import password_warnings


def strength_for_entropy(entropy):
    if entropy < 28:
        return "muy_debil"
    if entropy < 36:
        return "debil"
    if entropy < 60:
        return "media"
    if entropy < 80:
        return "fuerte"
    return "muy_fuerte"


def effective_entropy(entropy, warnings):
    penalty = 0
    for warning in warnings:
        penalty += {
            "common_password": 20,
            "sequence": 8,
            "repetition": 6,
            "date": 8,
            "leetspeak": 8,
        }.get(warning, 0)
    return max(0.0, entropy - penalty)


def strength_result(value, entropy=None, lang="es"):
    if entropy is None:
        import math
        alphabet = 0
        lower = any(c.islower() for c in value)
        upper = any(c.isupper() for c in value)
        digits = any(c.isdigit() for c in value)
        symbols = any(not c.isalnum() for c in value)
        alphabet = 26 * lower + 26 * upper + 10 * digits + 32 * symbols
        entropy = len(value) * math.log2(alphabet) if alphabet else 0

    warnings = password_warnings(value, lang)
    effective = effective_entropy(entropy, warnings)
    return {
        "entropy_bits": round(entropy, 1),
        "effective_entropy": round(effective, 1),
        "strength": strength_for_entropy(effective),
        "warnings": warnings,
    }

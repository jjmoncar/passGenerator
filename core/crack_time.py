ATTACK_RATES = {
    "online": 100,
    "offline_slow": 10_000,
    "offline_fast": 100_000_000_000,
}

TEXT = {
    "es": {"less": "menos de 1 minuto", "minute": "minuto", "minutes": "minutos",
           "hour": "hora", "hours": "horas", "day": "día", "days": "días",
           "week": "semana", "weeks": "semanas", "year": "año", "years": "años",
           "billion": "más de 1.000 millones de años"},
    "pt_BR": {"less": "menos de 1 minuto", "minute": "minuto", "minutes": "minutos",
              "hour": "hora", "hours": "horas", "day": "dia", "days": "dias",
              "week": "semana", "weeks": "semanas", "year": "ano", "years": "anos",
              "billion": "mais de 1.000 milhões de anos"},
    "en": {"less": "less than 1 minute", "minute": "minute", "minutes": "minutes",
           "hour": "hour", "hours": "hours", "day": "day", "days": "days",
           "week": "week", "weeks": "weeks", "year": "year", "years": "years",
           "billion": "more than 1 billion years"},
}


def format_number(value, lang):
    number = int(round(value))
    if lang in ("es", "pt_BR"):
        return f"{number:,}".replace(",", ".")
    return f"{number:,}"


def seconds_to_label(seconds, lang):
    text = TEXT.get(lang, TEXT["en"])
    if seconds >= 365.25 * 24 * 3600 * 1_000_000_000:
        return text["billion"]
    minutes = seconds / 60
    if minutes < 1:
        return text["less"]
    if minutes < 60:
        return f"{format_number(minutes, lang)} {text['minute'] if minutes < 1.5 else text['minutes']}"
    hours = minutes / 60
    if hours < 24:
        return f"{format_number(hours, lang)} {text['hour'] if hours < 1.5 else text['hours']}"
    days = hours / 24
    if days < 7:
        return f"{format_number(days, lang)} {text['day'] if days < 1.5 else text['days']}"
    weeks = days / 7
    if weeks < 52:
        return f"{format_number(weeks, lang)} {text['week'] if weeks < 1.5 else text['weeks']}"
    years = weeks / 52
    unit = text["year"] if years < 1.5 else text["years"]
    return f"{format_number(years, lang)} {unit}"


def crack_times(entropy, lang):
    scenario_values = {}
    for name, rate in ATTACK_RATES.items():
        try:
            seconds = (2 ** entropy / 2) / rate
        except OverflowError:
            seconds = float("inf")
        scenario_values[name] = {
            "value": seconds if seconds != float("inf") else None,
            "unit": "years",
            "label": seconds_to_label(seconds, lang) if seconds != float("inf") else TEXT[lang]["billion"],
        }
    return {"default": scenario_values["offline_fast"], "scenarios": scenario_values}

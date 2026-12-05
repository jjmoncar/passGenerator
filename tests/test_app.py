import math

from app import app
from core.crack_time import seconds_to_label
from core.generator import generate_passwords
from core.patterns import has_repetition, has_sequential_pattern


def test_minimum_length_backend():
    response = app.test_client().post("/api/generate", json={
        "count": 1, "length": 7, "method": "aleatoria", "lang": "es"
    })
    assert response.status_code == 400


def test_character_type_guarantees():
    data = {
        "count": 10,
        "length": 16,
        "method": "aleatoria",
        "charset": {"upper": True, "lower": True, "digits": True, "symbols": True},
        "lang": "en",
    }
    results = generate_passwords(data, "en")
    for item in results:
        value = item["value"]
        assert any(c.isupper() for c in value)
        assert any(c.islower() for c in value)
        assert any(c.isdigit() for c in value)
        assert any(not c.isalnum() for c in value)


def test_unique_passwords():
    results = generate_passwords({
        "count": 50,
        "length": 16,
        "method": "aleatoria",
        "charset": {"upper": True, "lower": True, "digits": True, "symbols": True},
        "lang": "es",
    }, "es")
    assert len({item["value"] for item in results}) == 50


def test_pin_entropy():
    results = generate_passwords({
        "count": 1,
        "length": 8,
        "method": "pin",
        "charset": {},
        "lang": "es",
    }, "es")
    assert abs(results[0]["entropy_bits"] - (8 * math.log2(10))) < 0.2


def test_pattern_detection():
    assert has_sequential_pattern("AbcdXk")
    assert has_repetition("AaaaX")


def test_crack_time_units():
    assert seconds_to_label(30, "es") == "menos de 1 minuto"
    assert "minutos" in seconds_to_label(300, "es")
    assert "hours" in seconds_to_label(7200, "en")
    assert "días" in seconds_to_label(172800, "es")
    assert "semanas" in seconds_to_label(1209600, "es")

"""Тесты для ассемблера УВМ."""
from src.main import translate, encode_to_bytes


def test_translate_push():
    """Проверяет трансляцию команды PUSH."""
    rows = [["PUSH", "100"]]
    prog = translate(rows)
    assert prog[0]["op"] == "PUSH"
    assert prog[0]["value"] == 100
    assert prog[0]["opcode"] == 21


def test_encode_push():
    """Проверяет кодирование PUSH в байты."""
    prog = [{"opcode": 21, "op": "PUSH", "value": 100}]
    data = encode_to_bytes(prog)
    # Проверяем, что длина 3 байта
    assert len(data) == 3
    # Проверяем, что старший байт соответствует ожиданиям
    assert data[0] == 0x95  # 0x95 = 149 (100 << 5 | 21)
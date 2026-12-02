"""Точка входа ассемблера."""
import argparse
import csv
import sys
from typing import Any, Dict, List

COMMANDS = {
    "PUSH": 21,
    "LOAD": 15,
    "STORE": 10,
    "NOT": 0,
}


def parse_csv(path: str) -> List[List[str]]:
    """Читает программу из CSV."""
    with open(path, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        return [row for row in reader if row]


def translate(rows: List[List[str]]) -> List[Dict[str, Any]]:
    """Переводит текст в промежуточное представление."""
    result = []
    for row in rows:
        if not row:
            continue
        op = row[0].upper()
        if op not in COMMANDS:
            raise ValueError(f"Неизвестная команда: {op}")
        
        cmd = {"opcode": COMMANDS[op], "op": op}
        if op == "PUSH":
            cmd["value"] = int(row[1])
        elif op in ("LOAD", "STORE"):
            cmd["offset"] = int(row[1])
        result.append(cmd)
    return result


def print_debug(prog: List[Dict[str, Any]]) -> None:
    """Выводит внутреннее представление."""
    for cmd in prog:
        if cmd["op"] == "PUSH":
            print(f"<{cmd['opcode']}, {cmd['value']}>")
        elif cmd["op"] in ("LOAD", "STORE"):
            print(f"<{cmd['opcode']}, {cmd['offset']}>")
        else:
            print(f"<{cmd['opcode']}>")


def encode_to_bytes(prog: List[Dict[str, Any]]) -> bytes:
    """Преобразует промежуточное представление в байты."""
    out = bytearray()
    for cmd in prog:
        opcode = cmd["opcode"]
        if cmd["op"] == "PUSH":
            val = cmd["value"]
            # Формат: A (5 бит) | B (16 бит). Всего 3 байта (Little Endian).
            # Склеиваем в 24-битное число: (B << 5) | A
            combined = (val << 5) | (opcode & 0x1F)
            b1 = combined & 0xFF          # Младший байт
            b2 = (combined >> 8) & 0xFF   # Средний байт
            b3 = (combined >> 16) & 0xFF  # Старший байт
            out.extend([b1, b2, b3])
        elif cmd["op"] in ("LOAD", "STORE"):
            off = cmd["offset"]
            # Формат: A (5 бит) | B (16 бит). Всего 3 байта (Little Endian).
            combined = (off << 5) | (opcode & 0x1F)
            b1 = combined & 0xFF
            b2 = (combined >> 8) & 0xFF
            b3 = (combined >> 16) & 0xFF
            out.extend([b1, b2, b3])
        elif cmd["op"] == "NOT":
            # Формат: 1 байт
            out.append(opcode & 0x1F)
    return bytes(out)


def main() -> None:
    """Запускает ассемблер."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, help="Входной CSV")
    parser.add_argument("--output", required=True, help="Выходной бинарник")
    parser.add_argument("--test", action="store_true", help="Режим теста")
    args = parser.parse_args()

    try:
        rows = parse_csv(args.input)
        prog = translate(rows)
        
        # Сохраняем в бинарный файл
        binary_data = encode_to_bytes(prog)
        with open(args.output, "wb") as f:
            f.write(binary_data)
        
        if args.test:
            print_debug(prog)
            print("\nМашинный код (байты):")
            print(", ".join(f"0x{b:02X}" for b in binary_data))
            print(f"\nВсего команд: {len(prog)}")
            
    except Exception as e:
        print(f"Ошибка: {e}", file=sys.stderr)


if __name__ == "__main__":
    main()
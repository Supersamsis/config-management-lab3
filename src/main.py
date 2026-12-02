"""Точка входа ассемблера и интерпретатора."""
import argparse
import csv
import sys
from typing import Any, Dict, List

from src.interpreter import UvmInterpreter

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
        op = row[0].upper().strip()
        if op not in COMMANDS:
            raise ValueError(f"Неизвестная команда: '{op}'")
        
        cmd = {"opcode": COMMANDS[op], "op": op}
        if op == "PUSH":
            cmd["value"] = int(row[1])
        elif op in ("LOAD", "STORE"):
            cmd["offset"] = int(row[1])
        result.append(cmd)
    return result


def encode_to_bytes(prog: List[Dict[str, Any]]) -> bytes:
    """Преобразует промежуточное представление в байты."""
    out = bytearray()
    for cmd in prog:
        opcode = cmd["opcode"]
        if cmd["op"] == "PUSH":
            val = cmd["value"]
            combined = (val << 5) | (opcode & 0x1F)
            out.extend([combined & 0xFF, (combined >> 8) & 0xFF, (combined >> 16) & 0xFF])
        elif cmd["op"] in ("LOAD", "STORE"):
            off = cmd["offset"]
            combined = (off << 5) | (opcode & 0x1F)
            out.extend([combined & 0xFF, (combined >> 8) & 0xFF, (combined >> 16) & 0xFF])
        elif cmd["op"] == "NOT":
            out.append(opcode & 0x1F)
    return bytes(out)


def main() -> None:
    """Запускает программу."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", help="Входной CSV")
    parser.add_argument("--output", help="Выходной бинарник")
    parser.add_argument("--test", action="store_true", help="Режим теста")
    
    # Параметры для интерпретатора
    parser.add_argument("--bin", help="Бинарный файл для запуска")
    parser.add_argument("--dump", help="Файл для дампа памяти")
    parser.add_argument("--start", type=int, default=0, help="Начало дампа")
    parser.add_argument("--end", type=int, default=10, help="Конец дампа")

    args = parser.parse_args()

    # 1. РЕЖИМ ИНТЕРПРЕТАТОРА
    if args.bin:
        try:
            with open(args.bin, "rb") as f:
                data = f.read()
            print(f"Отладка: прочитано {len(data)} байт.")
            interp = UvmInterpreter()
            interp.load_program(data)
            interp.execute()
            interp.dump_memory(args.start, args.end, args.dump)
            print("Интерпретация завершена. Дамп сохранен в", args.dump)
        except Exception as e:
            print(f"Ошибка интерпретатора: {e}")
        return

    # 2. РЕЖИМ АССЕМБЛЕРА
    if not args.input or not args.output:
        print("Ошибка: укажите --input и --output, или --bin")
        return

    try:
        rows = parse_csv(args.input)
        prog = translate(rows)
        
        binary_data = encode_to_bytes(prog)
        with open(args.output, "wb") as f:
            f.write(binary_data)
        
        if args.test:
            for cmd in prog:
                if cmd["op"] == "PUSH":
                    print(f"<{cmd['opcode']}, {cmd['value']}>")
                elif cmd["op"] in ("LOAD", "STORE"):
                    print(f"<{cmd['opcode']}, {cmd['offset']}>")
                else:
                    print(f"<{cmd['opcode']}>")
            print("\nМашинный код (байты):")
            print(", ".join(f"0x{b:02X}" for b in binary_data))
            print(f"\nВсего команд: {len(prog)}")
            
    except Exception as e:
        print(f"Ошибка: {e}", file=sys.stderr)


if __name__ == "__main__":
    main()
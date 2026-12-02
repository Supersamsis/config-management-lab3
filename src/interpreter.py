"""Интерпретатор УВМ."""
from typing import List


class UvmInterpreter:
    """Интерпретатор УВМ (Вариант 12)."""

    def __init__(self, memory_size: int = 1024):
        """Инициализация памяти и стека."""
        self.memory = [0] * memory_size
        self.stack: List[int] = []
        self.pc = 0
        self.program_length = 0

    def load_program(self, data: bytes) -> None:
        """Загружает байты в память команд."""
        for i, byte in enumerate(data):
            self.memory[i] = byte
        self.program_length = len(data)

    def execute(self) -> None:
        """Основной цикл интерпретации."""
        while self.pc < self.program_length:
            b1 = self.memory[self.pc]
            opcode = b1 & 0x1F

            if opcode == 21:  # PUSH
                b2 = self.memory[self.pc + 1]
                b3 = self.memory[self.pc + 2]
                combined = b1 | (b2 << 8) | (b3 << 16)
                value = (combined >> 5) & 0xFFFF
                self.stack.append(value)
                self.pc += 3
            elif opcode == 10:  # STORE
                b2 = self.memory[self.pc + 1]
                b3 = self.memory[self.pc + 2]
                combined = b1 | (b2 << 8) | (b3 << 16)
                offset = (combined >> 5) & 0xFFFF
                if not self.stack:
                    print("Ошибка: стек пуст при STORE")
                    return
                
                # Берем адрес со стека
                addr = self.stack.pop() + offset
                # Берем значение со стека
                if not self.stack:
                    print("Ошибка: нет значения для STORE")
                    return
                value = self.stack.pop()
                
                if 0 <= addr < len(self.memory):
                    self.memory[addr] = value
                else:
                    print(f"Ошибка: адрес {addr} вне диапазона")
                    return
                self.pc += 3
            elif opcode == 10:  # STORE
                b2 = self.memory[self.pc + 1]
                b3 = self.memory[self.pc + 2]
                combined = b1 | (b2 << 8) | (b3 << 16)
                offset = (combined >> 5) & 0xFFFF
                if len(self.stack) < 2:
                    print("Ошибка: недостаточно данных для STORE")
                    return
                
                # Внимание: сначала снимаем значение, потом адрес!
                value = self.stack.pop()
                addr = self.stack.pop() + offset
                
                if 0 <= addr < len(self.memory):
                    self.memory[addr] = value
                else:
                    print(f"Ошибка: адрес {addr} вне диапазона при STORE")
                    return
                self.pc += 3
            elif opcode == 0:  # NOT
                if not self.stack:
                    print("Ошибка: стек пуст при NOT")
                    return
                value = self.stack.pop()
                # Побитовое НЕ для 16-битного числа
                self.stack.append(~value & 0xFFFF)
                self.pc += 1
            else:
                break

    def dump_memory(self, start: int, end: int, path: str) -> None:
        """Сохраняет дамп памяти в CSV."""
        with open(path, "w", encoding="utf-8") as f:
            for i in range(start, end + 1):
                if 0 <= i < len(self.memory):
                    f.write(f"{i},{self.memory[i]}\n")
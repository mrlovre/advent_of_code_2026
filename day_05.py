from abc import ABC, abstractmethod
from typing import ClassVar, override

with open("input/day_05.txt") as file:
    commands_str = file.read().strip()


class Action(ABC):
    actions: ClassVar[list[type[Action]]] = []

    def __init_subclass__(cls) -> None:
        Action.actions.append(cls)

    @staticmethod
    def parse(command: str) -> Action:
        clean_command = command[1:-1]

        for action_cls in Action.actions:
            if action_cls.can_parse(clean_command):
                return action_cls.create_from(clean_command)

        raise ValueError(f"Unknown command: {command}")

    @staticmethod
    @abstractmethod
    def can_parse(clean_command: str) -> bool:
        pass

    @abstractmethod
    def execute(self, code: int) -> int:
        pass

    @classmethod
    @abstractmethod
    def create_from(cls, clean_command: str) -> Action:
        pass


class Append(Action):
    num: int

    def __init__(self, num: int):
        self.num = num

    @override
    @staticmethod
    def can_parse(clean_command: str) -> bool:
        return len(clean_command) == 1

    @override
    @classmethod
    def create_from(cls, clean_command: str) -> Action:
        return cls(int(clean_command))

    @override
    def execute(self, code: int) -> int:
        return int(f"{code}{self.num}")


class Mult(Action):
    num: int

    def __init__(self, num: int):
        self.num = num

    @override
    @staticmethod
    def can_parse(clean_command: str) -> bool:
        return clean_command.startswith("*")

    @override
    @classmethod
    def create_from(cls, clean_command: str) -> Action:
        return cls(int(clean_command[1:]))

    @override
    def execute(self, code: int) -> int:
        return code * self.num


class Div(Action):
    num: int

    def __init__(self, num: int):
        self.num = num

    @override
    @staticmethod
    def can_parse(clean_command: str) -> bool:
        return clean_command.startswith("/")

    @override
    @classmethod
    def create_from(cls, clean_command: str) -> Action:
        return cls(int(clean_command[1:]))

    @override
    def execute(self, code: int) -> int:
        return code // self.num


class Subst(Action):
    src: int
    dest: int

    def __init__(self, src: int, dest: int):
        self.src = src
        self.dest = dest

    @override
    @staticmethod
    def can_parse(clean_command: str) -> bool:
        return clean_command.find("->") != -1

    @override
    @classmethod
    def create_from(cls, clean_command: str) -> Action:
        src, dest = clean_command.split("->")
        src, dest = int(src), int(dest)
        return cls(src, dest)

    @override
    def execute(self, code: int) -> int:
        return int(f"{code}".replace(f"{self.src}", f"{self.dest}"))


class Oct(Action):
    @override
    @staticmethod
    def can_parse(clean_command: str) -> bool:
        return clean_command == "oct"

    @override
    @classmethod
    def create_from(cls, clean_command: str) -> Action:
        return cls()

    @override
    def execute(self, code: int) -> int:
        return int(oct(code)[2:])


class Bksp(Action):
    @override
    @staticmethod
    def can_parse(clean_command: str) -> bool:
        return clean_command == "bksp"

    @override
    @classmethod
    def create_from(cls, clean_command: str) -> Action:
        return cls()

    @override
    def execute(self, code: int) -> int:
        scode = f"{code}"
        code_length = len(scode)
        if code_length >= 2:
            return int(scode[: code_length - 1])
        else:
            return 0


commands = [Action.parse(command) for command in commands_str.split()]

numbers: set[int] = set()

from itertools import product

for actions in product(commands, repeat=3):
    num = 0

    for action in actions:
        num = action.execute(num)

    numbers.add(num)

print(sum(numbers))

numbers_all: set[int] = {0}
prev_numbers_len = None
numbers_len = len(numbers)

while prev_numbers_len != numbers_len:
    for number in numbers.copy():
        for command in commands:
            new_number = command.execute(number)

            if new_number > 9999:
                continue

            numbers.add(new_number)

    prev_numbers_len = numbers_len
    numbers_len = len(numbers)

print(sum(numbers))

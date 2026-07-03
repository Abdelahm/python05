import abc
import typing


NumericData: typing.TypeAlias = int | float | list[int | float]
TextData: typing.TypeAlias = str | list[str]
LogEntry: typing.TypeAlias = dict[str, str]
LogData: typing.TypeAlias = LogEntry | list[LogEntry]


class DataProcessor(abc.ABC):
    def __init__(self, name: str) -> None:
        self._name = name
        self._data: list[tuple[int, str]] = []
        self._next_rank = 0

    @abc.abstractmethod
    def validate(self, data: typing.Any) -> bool:
        pass

    @abc.abstractmethod
    def ingest(self, data: typing.Any) -> None:
        pass

    def output(self) -> tuple[int, str]:
        if len(self._data) == 0:
            raise IndexError("No processed data available")
        return self._data.pop(0)

    def _store(self, value: str) -> None:
        self._data.append((self._next_rank, value))
        self._next_rank += 1

    def name(self) -> str:
        return self._name

    def total_processed(self) -> int:
        return self._next_rank

    def remaining(self) -> int:
        return len(self._data)


class NumericProcessor(DataProcessor):
    def __init__(self) -> None:
        super().__init__("Numeric Processor")

    def validate(self, data: typing.Any) -> bool:
        if _is_number(data):
            return True
        if isinstance(data, list):
            return len(data) > 0 and all(_is_number(item) for item in data)
        return False

    def ingest(self, data: NumericData) -> None:
        if not self.validate(data):
            raise ValueError("Improper numeric data")

        if isinstance(data, list):
            for item in data:
                self._store(str(item))
        else:
            self._store(str(data))


class TextProcessor(DataProcessor):
    def __init__(self) -> None:
        super().__init__("Text Processor")

    def validate(self, data: typing.Any) -> bool:
        if isinstance(data, str):
            return True
        if isinstance(data, list):
            return len(data) > 0 and all(isinstance(item, str)
                                         for item in data)
        return False

    def ingest(self, data: TextData) -> None:
        if not self.validate(data):
            raise ValueError("Improper text data")
        if isinstance(data, str):
            self._store(data)
            return
        for item in data:
            self._store(item)


class LogProcessor(DataProcessor):
    def __init__(self) -> None:
        super().__init__("Log Processor")

    def validate(self, data: typing.Any) -> bool:
        if _is_log_entry(data):
            return True
        if isinstance(data, list):
            return len(data) > 0 and all(_is_log_entry(item) for item in data)
        return False

    def ingest(self, data: LogData) -> None:
        if not self.validate(data):
            raise ValueError("Improper log data")
        if isinstance(data, dict):
            self._store(_log_to_string(data))
            return
        for item in data:
            self._store(_log_to_string(item))


def _is_number(data: typing.Any) -> bool:
    return isinstance(data, (int, float)) and not isinstance(data, bool)


def _is_log_entry(data: typing.Any) -> bool:
    if not isinstance(data, dict):
        return False
    if len(data) == 0:
        return False
    return all(isinstance(key, str) and isinstance(value, str)
               for key, value in data.items())


def _log_to_string(entry: LogEntry) -> str:
    if "log_level" in entry and "log_message" in entry:
        return f"{entry['log_level']}: {entry['log_message']}"
    return ", ".join(f"{key}: {value}" for key, value in entry.items())


def _extract(proc: DataProcessor, label: str, count: int) -> None:
    for _ in range(count):
        rank, value = proc.output()
        print(f"{label} {rank}: {value}")


def main() -> None:
    print("=== Code Nexus - Data Processor ===")
    print()

    numeric = NumericProcessor()
    print("Testing Numeric Processor...")
    print(f"Trying to validate input '42': {numeric.validate(42)}")
    print(f"Trying to validate input 'Hello': {numeric.validate('Hello')}")
    print("Test invalid ingestion of string 'foo' without prior validation:")
    try:
        numeric.ingest("foo")  # type: ignore
    except ValueError as me:
        print(f"Got exception: {me}")
    print("Processing data: [1, 2, 3, 4, 5]")
    numeric.ingest([1, 2, 3, 4, 5])
    print("Extracting 3 values...")
    _extract(numeric, "Numeric value", 3)
    print()

    text = TextProcessor()
    print("Testing Text Processor...")
    print(f"Trying to validate input '42': {text.validate(42)}")
    print("Processing data: ['Hello', 'Nexus', 'World']")
    text.ingest(["Hello", "Nexus", "World"])
    print("Extracting 1 value...")
    _extract(text, "Text value", 1)
    print()

    logs = LogProcessor()
    print("Testing Log Processor...")
    print(f"Trying to validate input 'Hello': {logs.validate('Hello')}")
    log_data = [
        {
            "log_level": "NOTICE",
            "log_message": "Connection to server",
        },
        {
            "log_level": "ERROR",
            "log_message": "Unauthorized access!!",
        },
    ]
    print(f"Processing data: {log_data}")
    logs.ingest(log_data)
    print("Extracting 2 values...")
    _extract(logs, "Log entry", 2)


if __name__ == "__main__":
    main()

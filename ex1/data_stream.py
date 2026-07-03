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


class DataStream:
    def __init__(self) -> None:
        self._processors: list[DataProcessor] = []

    def register_processor(self, proc: DataProcessor) -> None:
        self._processors.append(proc)

    def process_stream(self, stream: list[typing.Any]) -> None:
        for element in stream:
            if not self._process_element(element):
                print("DataStream error - Can't process element in stream: "
                      f"{element}")

    def print_processors_stats(self) -> None:
        print("== DataStream statistics ==")
        if len(self._processors) == 0:
            print("No processor found, no data")
            print()
            return
        for processor in self._processors:
            print(f"{processor.name()}: "
                  f"total {processor.total_processed()} items processed, "
                  f"remaining {processor.remaining()} on processor")

    def _process_element(self, element: typing.Any) -> bool:
        for processor in self._processors:
            if processor.validate(element):
                processor.ingest(element)
                return True
        return False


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


def _consume(proc: DataProcessor, count: int) -> None:
    for _ in range(count):
        proc.output()


def main() -> None:
    print("=== Code Nexus - Data Stream ===")
    print("Initialize Data Stream...")

    stream = DataStream()
    stream.print_processors_stats()

    numeric = NumericProcessor()
    text = TextProcessor()
    logs = LogProcessor()

    batch: list[typing.Any] = [
        "Hello world",
        [3.14, -1, 2.71],
        [
            {
                "log_level": "WARNING",
                "log_message": "Telnet access! Use ssh instead",
            },
            {
                "log_level": "INFO",
                "log_message": "User wil is connected",
            },
        ],
        42,
        ["Hi", "five"],
    ]

    print("Registering Numeric Processor")
    print()
    stream.register_processor(numeric)
    print(f"Send first batch of data on stream: {batch}")
    stream.process_stream(batch)
    stream.print_processors_stats()

    print()
    print("Registering other data processors")
    stream.register_processor(text)
    stream.register_processor(logs)
    print("Send the same batch again")
    stream.process_stream(batch)
    stream.print_processors_stats()
    print()

    print("Consume some elements from the data processors: "
          "Numeric 3, Text 2, Log 1")
    _consume(numeric, 3)
    _consume(text, 2)
    _consume(logs, 1)
    stream.print_processors_stats()


if __name__ == "__main__":
    main()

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


class ExportPlugin(typing.Protocol):
    def process_output(self, data: list[tuple[int, str]]) -> None:
        pass


class CsvExportPlugin:
    def process_output(self, data: list[tuple[int, str]]) -> None:
        values = [_csv_escape(value) for _, value in data]
        print("CSV Output:")
        print(",".join(values))


class JsonExportPlugin:
    def process_output(self, data: list[tuple[int, str]]) -> None:
        items = [
            f'"item_{rank}": "{_json_escape(value)}"'
            for rank, value in data
        ]
        print("JSON Output:")
        print("{" + ", ".join(items) + "}")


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
        print()
        print("== DataStream statistics ==")
        if len(self._processors) == 0:
            print("No processor found, no data")
            return
        for processor in self._processors:
            print(f"{processor.name()}: "
                  f"total {processor.total_processed()} items processed, "
                  f"remaining {processor.remaining()} on processor")

    def output_pipeline(self, nb: int, plugin: ExportPlugin) -> None:
        if nb <= 0:
            return
        for processor in self._processors:
            exported: list[tuple[int, str]] = []
            for _ in range(nb):
                try:
                    exported.append(processor.output())
                except IndexError:
                    break
            if len(exported) > 0:
                plugin.process_output(exported)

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


def _csv_escape(value: str) -> str:
    if _has_csv_special_char(value):
        return '"' + value.replace('"', '""') + '"'
    return value


def _has_csv_special_char(value: str) -> bool:
    return "," in value or '"' in value or "\n" in value or "\r" in value


def _json_escape(value: str) -> str:
    escaped = value.replace("\\", "\\\\")
    escaped = escaped.replace('"', '\\"')
    escaped = escaped.replace("\n", "\\n")
    escaped = escaped.replace("\r", "\\r")
    escaped = escaped.replace("\t", "\\t")
    return escaped


def main() -> None:
    print("=== Code Nexus - Data Pipeline ===")
    print()
    print("Initialize Data Stream...")
    print()

    stream = DataStream()
    print()
    stream.print_processors_stats()
    print()

    print("Registering Processors")
    print()
    stream.register_processor(NumericProcessor())
    stream.register_processor(TextProcessor())
    stream.register_processor(LogProcessor())

    first_batch: list[typing.Any] = [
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
    print(f"Send first batch of data on stream: {first_batch}")
    stream.process_stream(first_batch)
    stream.print_processors_stats()
    print()

    print("Send 3 processed data from each processor to a CSV plugin:")
    stream.output_pipeline(3, CsvExportPlugin())
    stream.print_processors_stats()

    second_batch: list[typing.Any] = [
        21,
        ["I love AI", "LLMs are wonderful", "Stay healthy"],
        [
            {
                "log_level": "ERROR",
                "log_message": "500 server crash",
            },
            {
                "log_level": "NOTICE",
                "log_message": "Certificate expires in 10 days",
            },
        ],
        [32, 42, 64, 84, 128, 168],
        "World hello",
    ]
    print()
    print(f"Send another batch of data: {second_batch}")
    stream.process_stream(second_batch)
    stream.print_processors_stats()

    print("Send 5 processed data from each processor to a JSON plugin:")
    stream.output_pipeline(5, JsonExportPlugin())
    stream.print_processors_stats()


if __name__ == "__main__":
    main()

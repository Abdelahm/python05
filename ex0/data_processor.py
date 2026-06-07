""" I need to build a base class DataProcessor, then three specialized processors:
NumericProcessor, TextProcessor, and LogProcessor. The PDF requires DataProcessor 
to inherit from ABC, define abstract validate and ingest methods, and provide
 one shared output method. Python’s abc module is designed for exactly this: 
defining abstract base classes that subclasses must complete."""

""" Abstract class
Understand why DataProcessor should not be used directly. It is a contract.
Abstract methods
Learn @abc.abstractmethod. Your subclasses must implement validate and ingest.
Overriding
NumericProcessor.validate, TextProcessor.validate, and LogProcessor.validate all share the same method name, but each has different logic.
Internal storage
Each processor needs a queue-like list storing processed string values.
Rank/count
The output() method returns tuple[int, str]: the processing rank and the oldest stored value. It must remove that value from storage.
Validation vs ingestion
validate() returns True or False.
ingest() must raise an exception if the input is invalid. The subject explicitly asks you to test invalid ingestion without validatio """


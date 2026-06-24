from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import ClassVar


from loglens.exceptions import ValidationError

@dataclass
class LogEntry:
    """
    Represents a valid log entry with validation.
    
    Attributes:
        timestamp: When the log event occurred (must be datetime object)
        level: Log level (DEBUG, INFO, WARNING, ERROR, CRITICAL) - normalized to uppercase
        module: Source module name - whitespace trimmed
        message: Log message content - whitespace trimmed
    """

    ALLOWED_LEVELS: ClassVar[tuple[str, ...]] = ("DEBUG" , "INFO" , "WARNING" , "ERROR" , "CRITICAL")

    timestamp: datetime
    level: str
    module: str
    message: str

    def __post_init__(self):
        """Validate and normalize log entry fields."""
        if not isinstance(self.timestamp, datetime):
            raise TypeError("LogEntry timestamp must be a datetime object")
        if not isinstance(self.level, str):
            raise TypeError("LogEntry level must be a string")
        if not isinstance(self.module, str):
            raise TypeError("LogEntry module must be a string")
        if not isinstance(self.message, str):
            raise TypeError("LogEntry message must be a string")

        if not self.level or not self.level.strip():
            raise ValidationError("level", self.level, "An empty LEVEL field was passed")
        if not self.module or not self.module.strip():
            raise ValidationError("module", self.module, "An empty MODULE field was passed")
        if not self.message or not self.message.strip():
            raise ValidationError("message", self.message, "An empty MESSAGE field was passed")

        if self.level.strip().upper() not in self.ALLOWED_LEVELS:
            raise ValidationError("level", self.level, "The passed LEVEL parameter not included in the list of allowed parameters")

        self.level = self.level.strip().upper()
        self.module = self.module.strip()
        self.message = self.message.strip()


@dataclass
class ParseError:
    """
    Represents information about a log parsing error.
    
    Attributes:
        line_number: Line number where error occurred (must be >= 1)
        raw_line: The problematic raw log line - trailing \\r\\n removed automatically
        reason: Description of why the line failed to parse - whitespace trimmed
    """
    line_number: int
    raw_line: str
    reason: str

    def __post_init__(self):
        """Validate and normalize parse error fields."""
        if not isinstance(self.line_number, int):
            raise TypeError("ParseError line_number must be a int")
        if not isinstance(self.raw_line, str):
            raise TypeError("ParseError raw_line must be a string")
        if not isinstance(self.reason, str):
            raise TypeError("ParseError reason must be a string")

        if not self.reason or not self.reason.rstrip():
            raise ValidationError("reason", self.reason, "An empty REASON field was passed")

        if self.line_number < 1:
            raise ValidationError("line_number", self.line_number, "The passed LINE_NUMBER parameter is less than 1")

        self.raw_line = self.raw_line.rstrip("\n\r")
        self.reason = self.reason.strip()



@dataclass
class LogSummary:
    """
    Comprehensive summary of log file analysis results.
    
    Attributes:
        input_file: Path to the analyzed log file
        total_lines: Total number of lines in the file
        valid_lines_count: Number of successfully parsed lines
        broken_lines_count: Number of lines that failed to parse
        levels: Dictionary mapping log levels to their counts
        modules: Dictionary mapping module names to their counts
        first_event: Timestamp of earliest log event (None if no valid logs)
        last_event: Timestamp of latest log event (None if no valid logs)
        broken_lines: List of ParseError objects for failed lines
    
    Validation:
        - Sum of valid_lines_count + broken_lines_count must equal total_lines
        - All counter values must be non-negative
        - first_event must be <= last_event if both are present
        - broken_lines list length must match broken_lines_count
    """

    input_file: Path
    total_lines: int
    valid_lines_count: int
    broken_lines_count: int
    levels: dict[str, int]
    modules: dict[str, int]
    first_event: datetime | None
    last_event:  datetime | None
    broken_lines: list[ParseError] = field(default_factory=list)

    def __post_init__(self):
        """Validate log summary data integrity and consistency."""
        if not isinstance(self.input_file, Path):
            raise TypeError("LogSummary input_file must be a Path object")
        if not isinstance(self.total_lines, int):
            raise TypeError("LogSummary total_lines must be a int")
        if not isinstance(self.valid_lines_count, int):
            raise TypeError("LogSummary valid_lines_count must be a int")
        if not isinstance(self.broken_lines_count, int):
            raise TypeError("LogSummary broken_lines_count must be a int")
        if not isinstance(self.levels, dict):
            raise TypeError("LogSummary levels must be a dict")
        if not isinstance(self.modules, dict):
            raise TypeError("LogSummary modules must be a dict")
        if not isinstance(self.first_event, (datetime, type(None))):
            raise TypeError("LogSummary first_event must be a datetime object")
        if not isinstance(self.last_event, (datetime, type(None))):
            raise TypeError("LogSummary last_event must be a datetime object")
        if not isinstance(self.broken_lines, list):
            raise TypeError("LogSummary broken_lines must be a list")

        if self.total_lines < 0:
            raise ValidationError("total_lines", self.total_lines, "The passed TOTAL_LINES parameter must be greater than or equal to 0")
        if self.valid_lines_count < 0:
            raise ValidationError("valid_lines_count", self.valid_lines_count, "The passed VALID_LINES_COUNT parameter must be greater than or equal to  0")
        if self.broken_lines_count < 0:
            raise ValidationError("broken_lines_count", self.broken_lines_count, "The passed BROKEN_LINES_COUNT parameter must be greater than or equal to 0")
        if (self.valid_lines_count + self.broken_lines_count) != self.total_lines:
            raise ValidationError("total_lines, valid_lines_count, broken_lines_count", "total_lines, valid_lines_count, broken_lines_count",
                                  "The summa of valid_lines_count and broken_lines_count must be equal to total_lines")

        for key, value in self.levels.items():
            if not isinstance(value, int):
                raise ValidationError("levels", self.levels, "The passed LEVELS->VALUE parameter must be an int")
            if value < 0:
                raise ValidationError("levels", self.levels, f"The passed LEVELS parameter contains negative value in field {key}")

        for key, value in self.modules.items():
            if not isinstance(value, int):
                raise ValidationError("modules", self.modules, "The passed MODULES->VALUE parameter must be an int")
            if value < 0:
                raise ValidationError("modules", self.modules, f"The passed MODULES parameter contains negative value in field {key}")

        if self.first_event is not None and self.last_event is not None:
            if self.first_event > self.last_event:
                raise ValidationError("first_event, last_events", "first_event, last_events", "The passed FIRST_EVENT parameter must be less than or equal to LAST_EVENT")

        if len(self.broken_lines) != self.broken_lines_count:
            raise ValidationError("broken_lines", self.broken_lines, "Length of the passed BROKEN_LINES parameter must be equal to broken_lines_count")
        for element in self.broken_lines:
            if not isinstance(element, ParseError):
                raise ValidationError("broken_lines", self.broken_lines, "The passed BROKEN_LINES parameter must contains only ParseError objects")


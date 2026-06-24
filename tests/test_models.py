import pytest
from datetime import datetime
from pathlib import Path

from loglens.models import LogEntry, ParseError, LogSummary
from loglens.exceptions import ValidationError

@pytest.fixture
def log_entry_factory():
    def _create_log_entry(timestamp=None, level="INFO", module='Test module', message='Test message'):
        if timestamp is None:
            timestamp = datetime.now()
        log_entry = LogEntry(timestamp=timestamp, level=level, module=module, message=message)
        return log_entry
    return _create_log_entry

@pytest.fixture
def parse_error_factory():
    def _create_parse_error(line_number=1, raw_line="2024-01-01 INFO Test message", reason="Invalid format"):
        return ParseError(line_number=line_number, raw_line=raw_line, reason=reason)
    return _create_parse_error


@pytest.fixture
def log_summary_factory():
    def _create_log_summary(
        input_file=Path("test.log"),
        total_lines=10,
        valid_lines_count=8,
        broken_lines_count=2,
        levels={"INFO": 5, "ERROR": 3},
        modules={"main": 6, "auth": 2},
        first_event=datetime(2024, 1, 1, 10, 0, 0),
        last_event=datetime(2024, 1, 1, 12, 0, 0),
        broken_lines=None
    ):
        if broken_lines is None:
            if isinstance(broken_lines_count, int) and not isinstance(broken_lines_count, bool):
                if broken_lines_count > 0:
                    broken_lines = [
                        ParseError(line_number=i + 1, raw_line=f"bad line {i + 1}", reason=f"error {i + 1}")
                        for i in range(broken_lines_count)
                    ]
                else:
                    broken_lines = []
            else:
                broken_lines = []
        return LogSummary(
            input_file=input_file,
            total_lines=total_lines,
            valid_lines_count=valid_lines_count,
            broken_lines_count=broken_lines_count,
            levels=levels,
            modules=modules,
            first_event=first_event,
            last_event=last_event,
            broken_lines=broken_lines
        )
    return _create_log_summary

class TestLogEntry:
    # Positive testing
    def test_create_log_entry_correctly(self, log_entry_factory):
        log_entry = log_entry_factory()

        assert isinstance(log_entry, LogEntry)
        assert log_entry.level == "INFO"
        assert log_entry.module == "Test module"
        assert log_entry.message == "Test message"

    def test_create_log_entry_level_lowercase(self, log_entry_factory):
        log_entry = log_entry_factory(level="info")

        assert isinstance(log_entry, LogEntry)
        assert log_entry.level == "INFO"
        assert log_entry.module == "Test module"
        assert log_entry.message == "Test message"

    def test_create_log_entry_spaces_around_separators(self, log_entry_factory):
        log_entry = log_entry_factory(level="   INFO   ", module="   Test module   ", message="   Test message   ")

        assert isinstance(log_entry, LogEntry)
        assert log_entry.level == "INFO"
        assert log_entry.module == "Test module"
        assert log_entry.message == "Test message"

    # Negative testing
    def test_create_log_entry_timestamp_not_datetime(self, log_entry_factory):
        with pytest.raises(TypeError) as exc_info:
            log_entry_factory(timestamp="2026-06-11 14:32:10")

        assert exc_info.type is TypeError
        assert "LogEntry timestamp must be a datetime object" in str(exc_info.value)

    def test_create_log_entry_level_not_string(self, log_entry_factory):
        with pytest.raises(TypeError) as exc_info:
            log_entry_factory(level=None)

        assert exc_info.type is TypeError
        assert "LogEntry level must be a string" in str(exc_info.value)

    def test_create_log_entry_module_not_string(self, log_entry_factory):
        with pytest.raises(TypeError) as exc_info:
            log_entry_factory(module=None)

        assert exc_info.type is TypeError
        assert "LogEntry module must be a string" in str(exc_info.value)

    def test_create_log_entry_message_not_string(self, log_entry_factory):
        with pytest.raises(TypeError) as exc_info:
            log_entry_factory(message=None)

        assert exc_info.type is TypeError
        assert "LogEntry message must be a string" in str(exc_info.value)

    def test_create_log_entry_empty_level(self, log_entry_factory):
        with pytest.raises(ValidationError) as exc_info:
            log_entry_factory(level="   ")

        assert exc_info.type is ValidationError
        assert "An empty LEVEL field was passed" in str(exc_info.value)

    def test_create_log_entry_empty_module(self, log_entry_factory):
        with pytest.raises(ValidationError) as exc_info:
            log_entry_factory(module="   ")

        assert exc_info.type is ValidationError
        assert "An empty MODULE field was passed" in str(exc_info.value)

    def test_create_log_entry_empty_message(self, log_entry_factory):
        with pytest.raises(ValidationError) as exc_info:
            log_entry_factory(message="   ")

        assert exc_info.type is ValidationError
        assert "An empty MESSAGE field was passed" in str(exc_info.value)

    def test_create_log_entry_level_not_allowed(self, log_entry_factory):
        with pytest.raises(ValidationError) as exc_info:
            log_entry_factory(level="BLOCKER")

        assert exc_info.type is ValidationError
        assert "The passed LEVEL parameter not included in the list of allowed parameters" in str(exc_info.value)


class TestParseError:
    # Positive testing
    def test_create_parse_error_correctly(self, parse_error_factory):
        parse_error = parse_error_factory()

        assert isinstance(parse_error, ParseError)
        assert parse_error.line_number == 1
        assert parse_error.raw_line == "2024-01-01 INFO Test message"
        assert parse_error.reason == "Invalid format"

    def test_create_parse_error_raw_line_with_r(self, parse_error_factory):
        parse_error = parse_error_factory(raw_line="2024-01-01 INFO Test message\r")

        assert isinstance(parse_error, ParseError)
        assert parse_error.raw_line == "2024-01-01 INFO Test message"
        assert "\r" not in parse_error.raw_line

    def test_create_parse_error_raw_line_with_rn(self, parse_error_factory):
        parse_error = parse_error_factory(raw_line="2024-01-01 INFO Test message\r\n")

        assert isinstance(parse_error, ParseError)
        assert parse_error.raw_line == "2024-01-01 INFO Test message"
        assert "\r" not in parse_error.raw_line
        assert "\n" not in parse_error.raw_line

    def test_create_parse_error_reason_with_spaces(self, parse_error_factory):
        parse_error = parse_error_factory(reason="   Invalid format   ")

        assert isinstance(parse_error, ParseError)
        assert parse_error.reason == "Invalid format"

    def test_create_parse_error_line_number_minimum(self, parse_error_factory):
        parse_error = parse_error_factory(line_number=1)

        assert isinstance(parse_error, ParseError)
        assert parse_error.line_number == 1

    def test_create_parse_error_raw_line_empty_string(self, parse_error_factory):
        parse_error = parse_error_factory(raw_line="")

        assert isinstance(parse_error, ParseError)
        assert parse_error.raw_line == ""

    # Negative testing
    def test_create_parse_error_line_number_not_int(self, parse_error_factory):
        with pytest.raises(TypeError) as exc_info:
            parse_error_factory(line_number="1")

        assert exc_info.type is TypeError
        assert "ParseError line_number must be a int" in str(exc_info.value)

    def test_create_parse_error_raw_line_not_string(self, parse_error_factory):
        with pytest.raises(TypeError) as exc_info:
            parse_error_factory(raw_line=None)

        assert exc_info.type is TypeError
        assert "ParseError raw_line must be a string" in str(exc_info.value)

    def test_create_parse_error_reason_not_string(self, parse_error_factory):
        with pytest.raises(TypeError) as exc_info:
            parse_error_factory(reason=None)

        assert exc_info.type is TypeError
        assert "ParseError reason must be a string" in str(exc_info.value)

    def test_create_parse_error_empty_reason(self, parse_error_factory):
        with pytest.raises(ValidationError) as exc_info:
            parse_error_factory(reason="   ")

        assert exc_info.type is ValidationError
        assert "An empty REASON field was passed" in str(exc_info.value)

    def test_create_parse_error_line_number_less_than_1(self, parse_error_factory):
        with pytest.raises(ValidationError) as exc_info:
            parse_error_factory(line_number=0)

        assert exc_info.type is ValidationError
        assert "The passed LINE_NUMBER parameter is less than 1" in str(exc_info.value)

    def test_create_parse_error_line_number_negative(self, parse_error_factory):
        with pytest.raises(ValidationError) as exc_info:
            parse_error_factory(line_number=-5)

        assert exc_info.type is ValidationError
        assert "The passed LINE_NUMBER parameter is less than 1" in str(exc_info.value)

class TestLogSummary:
    # Positive testing
    def test_create_log_summary_correctly(self, log_summary_factory):
        summary = log_summary_factory(
            total_lines=8,
            valid_lines_count=8,
            broken_lines_count=0,
            broken_lines=[]
        )

        assert isinstance(summary, LogSummary)
        assert summary.input_file == Path("test.log")
        assert summary.total_lines == 8
        assert summary.valid_lines_count == 8
        assert summary.broken_lines_count == 0
        assert summary.levels == {"INFO": 5, "ERROR": 3}
        assert summary.modules == {"main": 6, "auth": 2}
        assert summary.first_event == datetime(2024, 1, 1, 10, 0, 0)
        assert summary.last_event == datetime(2024, 1, 1, 12, 0, 0)
        assert summary.broken_lines == []

    def test_create_log_summary_all_counters_zero(self, log_summary_factory):
        summary = log_summary_factory(
            total_lines=0,
            valid_lines_count=0,
            broken_lines_count=0,
            levels={},
            modules={},
            first_event=None,
            last_event=None,
            broken_lines=[]
        )

        assert isinstance(summary, LogSummary)
        assert summary.total_lines == 0
        assert summary.valid_lines_count == 0
        assert summary.broken_lines_count == 0
        assert summary.levels == {}
        assert summary.modules == {}
        assert summary.first_event is None
        assert summary.last_event is None
        assert summary.broken_lines == []

    def test_create_log_summary_first_event_equals_last_event(self, log_summary_factory):
        dt = datetime(2024, 1, 1, 12, 0, 0)
        summary = log_summary_factory(
            total_lines=1,
            valid_lines_count=1,
            broken_lines_count=0,
            levels={"INFO": 1},
            modules={"main": 1},
            first_event=dt,
            last_event=dt
        )

        assert isinstance(summary, LogSummary)
        assert summary.first_event == summary.last_event

    def test_create_log_summary_both_events_none(self, log_summary_factory):
        summary = log_summary_factory(
            total_lines=0,
            valid_lines_count=0,
            broken_lines_count=0,
            levels={},
            modules={},
            first_event=None,
            last_event=None,
            broken_lines=[]
        )

        assert summary.first_event is None
        assert summary.last_event is None

    def test_create_log_summary_empty_levels(self, log_summary_factory):
        summary = log_summary_factory(levels={})

        assert isinstance(summary, LogSummary)
        assert summary.levels == {}

    def test_create_log_summary_empty_modules(self, log_summary_factory):
        summary = log_summary_factory(modules={})

        assert isinstance(summary, LogSummary)
        assert summary.modules == {}

    def test_create_log_summary_with_broken_lines(self, log_summary_factory):
        broken_lines = [
            ParseError(line_number=1, raw_line="bad line 1", reason="error 1"),
            ParseError(line_number=2, raw_line="bad line 2", reason="error 2"),
        ]
        summary = log_summary_factory(
            total_lines=10,
            valid_lines_count=8,
            broken_lines_count=2,
            broken_lines=broken_lines
        )

        assert isinstance(summary, LogSummary)
        assert len(summary.broken_lines) == 2
        assert summary.broken_lines[0].line_number == 1
        assert summary.broken_lines[1].line_number == 2

    def test_create_log_summary_broken_lines_count_zero(self, log_summary_factory):
        summary = log_summary_factory(
            total_lines=10,
            valid_lines_count=10,
            broken_lines_count=0,
            broken_lines=[]
        )

        assert summary.broken_lines_count == 0
        assert summary.broken_lines == []

    # Negative testing
    def test_create_log_summary_input_file_not_path(self, log_summary_factory):
        with pytest.raises(TypeError) as exc_info:
            log_summary_factory(input_file="test.log")

        assert exc_info.type is TypeError
        assert "LogSummary input_file must be a Path object" in str(exc_info.value)

    def test_create_log_summary_total_lines_not_int(self, log_summary_factory):
        with pytest.raises(TypeError) as exc_info:
            log_summary_factory(total_lines="10")

        assert exc_info.type is TypeError
        assert "LogSummary total_lines must be a int" in str(exc_info.value)

    def test_create_log_summary_valid_lines_count_not_int(self, log_summary_factory):
        with pytest.raises(TypeError) as exc_info:
            log_summary_factory(valid_lines_count="8")

        assert exc_info.type is TypeError
        assert "LogSummary valid_lines_count must be a int" in str(exc_info.value)

    def test_create_log_summary_broken_lines_count_not_int(self, log_summary_factory):
        with pytest.raises(TypeError) as exc_info:
            log_summary_factory(broken_lines_count="2")

        assert exc_info.type is TypeError
        assert "LogSummary broken_lines_count must be a int" in str(exc_info.value)

    def test_create_log_summary_levels_not_dict(self, log_summary_factory):
        with pytest.raises(TypeError) as exc_info:
            log_summary_factory(levels="not a dict")

        assert exc_info.type is TypeError
        assert "LogSummary levels must be a dict" in str(exc_info.value)

    def test_create_log_summary_modules_not_dict(self, log_summary_factory):
        with pytest.raises(TypeError) as exc_info:
            log_summary_factory(modules="not a dict")

        assert exc_info.type is TypeError
        assert "LogSummary modules must be a dict" in str(exc_info.value)

    def test_create_log_summary_first_event_not_datetime_or_none(self, log_summary_factory):
        with pytest.raises(TypeError) as exc_info:
            log_summary_factory(first_event="2024-01-01")

        assert exc_info.type is TypeError
        assert "LogSummary first_event must be a datetime object" in str(exc_info.value)

    def test_create_log_summary_last_event_not_datetime_or_none(self, log_summary_factory):
        with pytest.raises(TypeError) as exc_info:
            log_summary_factory(last_event="2024-01-01")

        assert exc_info.type is TypeError
        assert "LogSummary last_event must be a datetime object" in str(exc_info.value)

    def test_create_log_summary_broken_lines_not_list(self, log_summary_factory):
        with pytest.raises(TypeError) as exc_info:
            log_summary_factory(broken_lines="not a list")

        assert exc_info.type is TypeError
        assert "LogSummary broken_lines must be a list" in str(exc_info.value)

    def test_create_log_summary_total_lines_negative(self, log_summary_factory):
        with pytest.raises(ValidationError) as exc_info:
            log_summary_factory(total_lines=-1)

        assert exc_info.type is ValidationError
        assert "The passed TOTAL_LINES parameter must be greater than or equal to 0" in str(exc_info.value)

    def test_create_log_summary_valid_lines_count_negative(self, log_summary_factory):
        with pytest.raises(ValidationError) as exc_info:
            log_summary_factory(valid_lines_count=-1)

        assert exc_info.type is ValidationError
        assert "The passed VALID_LINES_COUNT parameter must be greater than or equal to  0" in str(exc_info.value)

    def test_create_log_summary_broken_lines_count_negative(self, log_summary_factory):
        with pytest.raises(ValidationError) as exc_info:
            log_summary_factory(broken_lines_count=-1)

        assert exc_info.type is ValidationError
        assert "The passed BROKEN_LINES_COUNT parameter must be greater than or equal to 0" in str(exc_info.value)

    def test_create_log_summary_sum_not_equal_total(self, log_summary_factory):
        with pytest.raises(ValidationError) as exc_info:
            log_summary_factory(
                total_lines=10,
                valid_lines_count=7,
                broken_lines_count=2
            )

        assert exc_info.type is ValidationError
        assert "The summa of valid_lines_count and broken_lines_count must be equal to total_lines" in str(exc_info.value)

    def test_create_log_summary_levels_contains_non_int_value(self, log_summary_factory):
        with pytest.raises(ValidationError) as exc_info:
            log_summary_factory(levels={"INFO": "5"})

        assert exc_info.type is ValidationError
        assert "The passed LEVELS->VALUE parameter must be an int" in str(exc_info.value)

    def test_create_log_summary_levels_contains_negative_value(self, log_summary_factory):
        with pytest.raises(ValidationError) as exc_info:
            log_summary_factory(levels={"INFO": -1})

        assert exc_info.type is ValidationError
        assert "The passed LEVELS parameter contains negative value in field INFO" in str(exc_info.value)

    def test_create_log_summary_modules_contains_non_int_value(self, log_summary_factory):
        with pytest.raises(ValidationError) as exc_info:
            log_summary_factory(modules={"main": "6"})

        assert exc_info.type is ValidationError
        assert "The passed MODULES->VALUE parameter must be an int" in str(exc_info.value)

    def test_create_log_summary_modules_contains_negative_value(self, log_summary_factory):
        with pytest.raises(ValidationError) as exc_info:
            log_summary_factory(modules={"main": -1})

        assert exc_info.type is ValidationError
        assert "The passed MODULES parameter contains negative value in field main" in str(exc_info.value)

    def test_create_log_summary_first_event_greater_than_last_event(self, log_summary_factory):
        with pytest.raises(ValidationError) as exc_info:
            log_summary_factory(
                first_event=datetime(2024, 1, 1, 12, 0, 0),
                last_event=datetime(2024, 1, 1, 10, 0, 0)
            )

        assert exc_info.type is ValidationError
        assert "The passed FIRST_EVENT parameter must be less than or equal to LAST_EVENT" in str(exc_info.value)

    def test_create_log_summary_broken_lines_length_mismatch(self, log_summary_factory):
        broken_lines = [
            ParseError(line_number=1, raw_line="bad", reason="error")
        ]
        with pytest.raises(ValidationError) as exc_info:
            log_summary_factory(
                total_lines=10,
                valid_lines_count=8,
                broken_lines_count=2,
                broken_lines=broken_lines
            )

        assert exc_info.type is ValidationError
        assert "Length of the passed BROKEN_LINES parameter must be equal to broken_lines_count" in str(exc_info.value)

    def test_create_log_summary_broken_lines_contains_non_parse_error(self, log_summary_factory):
        with pytest.raises(ValidationError) as exc_info:
            log_summary_factory(
                total_lines=10,
                valid_lines_count=9,
                broken_lines_count=1,
                broken_lines=["not a ParseError"]
            )

        assert exc_info.type is ValidationError
        assert "The passed BROKEN_LINES parameter must contains only ParseError objects" in str(exc_info.value)


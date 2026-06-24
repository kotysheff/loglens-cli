class LogLensError(Exception):
    """Base exception for LogLens application"""
    def __init__(self, message: str, *args: object):
        self.message = message
        self.args = args
        super().__init__(message, *args)

    def __str__(self) -> str:
        return f"<{self.__class__.__name__}> - {self.message}"

class ValidationError(LogLensError):
    """Exception raised when a validation error occurs"""
    def __init__(self, field: str, value: str, reason: str):
        self.field = field
        self.value = value
        self.reason = reason

        super().__init__(f"Validation error for {self.field}: {self.value} ({self.reason})")

class ParseError(LogLensError):
    """Exception raised when a parse error occurs"""
    def __init__(self, line_number: int, line: str, reason: str):
        self.line_number = line_number
        self.line = line
        self.reason = reason

        display_line = self.line
        if len(display_line) > 37:
            display_line = display_line[:37] + "..."

        super().__init__(f"Parse error for {self.line_number}: {display_line}, ({self.reason})")
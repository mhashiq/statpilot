"""
StatPilot exceptions.

All StatPilot-specific exceptions inherit from StatPilotError so callers
can catch the whole family with a single except clause.
"""


class StatPilotError(Exception):
    """Base class for all StatPilot exceptions."""


class StatPilotValidationError(StatPilotError):
    """
    Raised when input data fails validation checks.

    Parameters
    ----------
    message : str
        Human-readable description of what failed and how to fix it.
    """


class StatPilotNotImplementedError(StatPilotError):
    """
    Raised when a requested operation is not yet implemented.

    Used to signal v0.2+ features called in v0.1.
    """

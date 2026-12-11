"""Exception hierarchy. All input problems derive from InputError."""


class InputError(Exception):
    """Base class for all errors caused by invalid input data."""


class AlertValidationError(InputError):
    """The alert JSON does not match the expected format."""


class TopologyValidationError(InputError):
    """The topology JSON does not match the expected format."""


class UnknownNodeError(InputError):
    """A node id was requested that is not in the graph."""

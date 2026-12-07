class InvalidInput(ValueError):
    """Invalid records, paths, identities or operational inputs (CLI exit 2)."""


class Blocked(Exception):
    """A well-formed operation blocked by ownership, sequence or a gate (exit 1)."""

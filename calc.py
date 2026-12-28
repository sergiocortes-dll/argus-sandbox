"""Simple arithmetic helpers."""


def add(a: int | float, b: int | float) -> int | float:
    """Return the sum of two numbers.

    >>> add(2, 3)
    5
    >>> add(-2, 3)
    1
    >>> add(0.5, 0.25)
    0.75
    """
    return a + b

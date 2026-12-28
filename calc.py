"""Basic arithmetic helpers."""


def multiply(a, b):
    """Return the product of a and b.

    Works for any values that support the ``*`` operator, such as ints and
    floats. Python integers have arbitrary precision, so large values do not
    overflow.
    """
    return a * b

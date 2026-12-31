"""Command-line dice roller: parses expressions such as 2d6+3, rolls them and prints the result.

Standard library only. Run as: python dados/dice.py 2d6+3
"""

from __future__ import annotations

import argparse
import random
import re
import sys
from dataclasses import dataclass
from typing import List, Optional, Sequence, TextIO

MAX_DICE = 100
MIN_SIDES = 2
MAX_SIDES = 1000
MIN_TIMES = 1
MAX_TIMES = 20

# [count]d<sides>[+|-modifier], for example d20, 2d6, 2D6+3, 4d8-1.
# The count defaults to 1 when omitted. Ranges are checked after matching.
_EXPRESSION_RE = re.compile(r"^([0-9]*)[dD]([0-9]+)([+-][0-9]+)?$")


@dataclass(frozen=True)
class Expression:
    """A parsed dice expression: `count` dice with `sides` faces, plus `modifier`."""

    count: int
    sides: int
    modifier: int = 0


@dataclass(frozen=True)
class RollResult:
    """The individual die values and their total, including the modifier."""

    dice: List[int]
    total: int


def parse_expression(text: str) -> Expression:
    """Parse a dice expression such as "2d6+3".

    Surrounding whitespace is ignored. Raises ValueError with a readable message
    when the text is not a valid expression or a value is out of range.
    """
    stripped = text.strip()
    if not stripped:
        raise ValueError("expression is empty; use NdS or NdS+K, for example 2d6+3")

    match = _EXPRESSION_RE.match(stripped)
    if match is None:
        raise ValueError(
            f"invalid expression {stripped!r}; use NdS or NdS+K, for example 2d6+3"
        )

    count_text, sides_text, modifier_text = match.groups()
    count = int(count_text) if count_text else 1
    sides = int(sides_text)
    modifier = int(modifier_text) if modifier_text else 0

    if not 1 <= count <= MAX_DICE:
        raise ValueError(f"number of dice must be between 1 and {MAX_DICE}, got {count}")
    if not MIN_SIDES <= sides <= MAX_SIDES:
        raise ValueError(
            f"number of sides must be between {MIN_SIDES} and {MAX_SIDES}, got {sides}"
        )

    return Expression(count=count, sides=sides, modifier=modifier)


def roll(expression: Expression, rng: Optional[random.Random] = None) -> RollResult:
    """Roll every die in `expression` using `rng` and return the values and total."""
    generator = rng if rng is not None else random.Random()
    dice = [generator.randint(1, expression.sides) for _ in range(expression.count)]
    return RollResult(dice=dice, total=sum(dice) + expression.modifier)


def format_result(text: str, result: RollResult) -> List[str]:
    """Return the output lines: the expression, one line per die, then the total."""
    lines = [text.strip()]
    lines.extend(f"die {index}: {value}" for index, value in enumerate(result.dice, start=1))
    lines.append(f"total: {result.total}")
    return lines


def main(
    argv: Optional[Sequence[str]] = None,
    rng: Optional[random.Random] = None,
    stdout: Optional[TextIO] = None,
    stderr: Optional[TextIO] = None,
) -> int:
    """Run the command. Returns 0 on success and 2 on an invalid expression or --times.

    argparse also exits with status 2 when the expression argument is missing.
    `rng`, `stdout` and `stderr` default to the random generator and standard streams.
    """
    out = stdout if stdout is not None else sys.stdout
    err = stderr if stderr is not None else sys.stderr

    parser = argparse.ArgumentParser(
        prog="dice.py",
        description="Roll dice from an expression such as 2d6+3 (NdS or NdS+K).",
    )
    parser.add_argument("expression", help="dice expression, for example 2d6+3")
    parser.add_argument(
        "--times",
        type=int,
        default=1,
        metavar="N",
        help=f"roll the expression N times, from {MIN_TIMES} to {MAX_TIMES} (default 1)",
    )
    args = parser.parse_args(argv)

    if not MIN_TIMES <= args.times <= MAX_TIMES:
        print(
            f"error: --times must be between {MIN_TIMES} and {MAX_TIMES}, got {args.times}",
            file=err,
        )
        return 2

    try:
        expression = parse_expression(args.expression)
    except ValueError as exc:
        print(f"error: {exc}", file=err)
        return 2

    for _ in range(args.times):
        result = roll(expression, rng)
        for line in format_result(args.expression, result):
            print(line, file=out)
    return 0


if __name__ == "__main__":
    sys.exit(main())

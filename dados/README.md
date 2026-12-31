# dados

A command-line dice roller. It uses only the Python standard library.

## Usage

Run from the repository root:

```
python dados/dice.py 2d6+3
```

Example output:

```
2d6+3
die 1: 4
die 2: 6
total: 13
```

## Expression format

- `NdS`: roll N dice with S sides, for example `2d6`.
- `NdS+K` or `NdS-K`: add or subtract a constant K, for example `4d8-1`.
- The count N may be omitted; `d20` means one 20-sided die.
- The letter `d` may be upper or lower case (`2D6`).
- Surrounding whitespace is ignored. Spaces inside the expression are not allowed (`2d6 + 3` is rejected).

Limits:

- Dice count: 1 to 100.
- Sides: 2 to 1000.

## Exit codes

| Code | Meaning |
|------|---------|
| 0    | Rolled successfully. |
| 2    | Invalid expression or out-of-range value. The message goes to stderr. |
| 2    | No expression given (argparse usage error). |

## Running the tests

From the repository root:

```
python -m unittest discover -s dados
```

The tests use a scripted random source, so they do not depend on chance.

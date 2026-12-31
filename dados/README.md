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

To roll the same expression several times, use `--times N`:

```
python dados/dice.py --times 2 2d6+3
```

Example output (each roll is a block in the same format as above):

```
2d6+3
die 1: 4
die 2: 6
total: 13
2d6+3
die 1: 1
die 2: 2
total: 6
```

## Options

- `--times N`: roll the expression N times and print every roll, one after the other. N must be from 1 to 20. The default is 1. The flag may appear before or after the expression.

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
| 2    | Invalid expression, out-of-range value, or `--times` outside 1 to 20. The message goes to stderr. |
| 2    | No expression given (argparse usage error). |

## Running the tests

From the repository root:

```
python -m unittest discover -s dados
```

The tests use a scripted random source, so they do not depend on chance.

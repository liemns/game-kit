"""Check declared UI layout constraints against normalized geometry from a game."""

import argparse
import json
import math
import sys
from pathlib import Path
from typing import NamedTuple


class Rect(NamedTuple):
    left: float
    top: float
    right: float
    bottom: float


def number(value, *, nonnegative=False):
    if type(value) not in (int, float) or not math.isfinite(value):
        raise ValueError("expected a finite number")
    if nonnegative and value < 0:
        raise ValueError("expected a nonnegative number")
    return value


def rectangle(raw):
    x, y, width, height = raw
    left, top = number(x), number(y)
    right = number(left + number(width, nonnegative=True))
    bottom = number(top + number(height, nonnegative=True))
    return Rect(left, top, right, bottom)


def check_contains(rule, rects):
    outer = rects[rule["outer"]]
    inner = rects[rule["inner"]]
    left, top, right, bottom = (
        number(value, nonnegative=True) for value in rule["padding"]
    )
    return (
        inner.left >= outer.left + left
        and inner.top >= outer.top + top
        and inner.right <= outer.right - right
        and inner.bottom <= outer.bottom - bottom
    )


def check_separate(rule, rects):
    first = rects[rule["a"]]
    second = rects[rule["b"]]
    if rule["a"] == rule["b"]:
        raise ValueError("separation requires two different rectangles")
    gap = number(rule["gap"], nonnegative=True)
    horizontal = max(first.left - second.right, second.left - first.right)
    vertical = max(first.top - second.bottom, second.top - first.bottom)
    distances = {"x": horizontal, "y": vertical, "either": max(horizontal, vertical)}
    return distances[rule["axis"]] >= gap


def check_min_size(rule, rects):
    rect = rects[rule["rect"]]
    min_width = number(rule["width"], nonnegative=True)
    min_height = number(rule["height"], nonnegative=True)
    return rect.right - rect.left >= min_width and rect.bottom - rect.top >= min_height


CHECKS = {
    "contains": check_contains,
    "separate": check_separate,
    "min_size": check_min_size,
}


def verify(document):
    cases = document["cases"]
    if not isinstance(cases, list) or not cases:
        raise ValueError("cases must be a nonempty array")
    seen = set()
    failures = []
    count = 0
    for case in cases:
        case_id = case["id"]
        if not isinstance(case_id, str) or not case_id.strip() or case_id in seen:
            raise ValueError("case IDs must be nonempty and unique")
        seen.add(case_id)
        try:
            unknown = case.keys() - (CHECKS.keys() | {"id", "rects"})
            if unknown:
                raise ValueError(f"unknown fields: {', '.join(sorted(unknown))}")
            rects = {name: rectangle(raw) for name, raw in case["rects"].items()}
            case_count = 0
            for kind, check in CHECKS.items():
                rules = case.get(kind, [])
                if not isinstance(rules, list):
                    raise ValueError(f"{kind} must be an array")
                for index, rule in enumerate(rules, 1):
                    try:
                        passed = check(rule, rects)
                    except (KeyError, TypeError, ValueError, OverflowError) as error:
                        raise ValueError(f"{kind}[{index}]: {error}") from error
                    if not passed:
                        failures.append(f"{case_id} {kind}[{index}]: {rule}")
                    case_count += 1
            if case_count == 0:
                raise ValueError("expected at least one declared check")
            count += case_count
        except (AttributeError, KeyError, TypeError, ValueError, OverflowError) as error:
            raise ValueError(f"{case_id}: {error}") from error
    return count, len(cases), failures


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("measurements", type=Path)
    path = parser.parse_args().measurements
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        count, cases, failures = verify(data)
    except (KeyError, OSError, TypeError, ValueError) as error:
        print(f"Invalid measurements: {error}", file=sys.stderr)
        return 2

    for failure in failures:
        print(f"FAIL {failure}")
    print(f"Checked {count} declared constraints across {cases} cases; {len(failures)} failed.")
    return int(bool(failures))


if __name__ == "__main__":
    sys.exit(main())

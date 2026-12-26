#!/usr/bin/env python3
"""Load cases from the unified evaluation file.

The canonical file is data/eval.json. Each case has a ``split`` field.
``combined`` returns all 159 cases for the primary product-level evaluation;
formal (60), extended (49), and historical (50) remain diagnostic views.
Legacy case files without a split field are accepted as a single set so the
helper stays usable for ad-hoc experiments.
"""
import json
import os
import sys


def load_cases(path, split="combined"):
    """Return (document, selected_cases) after optional split filtering."""
    with open(path, encoding="utf-8") as f:
        document = json.load(f)
    cases = document.get("cases", [])
    if not isinstance(cases, list):
        raise ValueError(f"{path}: top-level 'cases' must be a list")
    has_split = any("split" in case for case in cases)
    if split and split != "combined" and has_split:
        available = {case.get("split") for case in cases}
        if split not in available:
            raise ValueError(f"{path}: unknown split {split!r}; available: {sorted(available)}")
        cases = [case for case in cases if case.get("split") == split]
    return document, cases


def main():
    if len(sys.argv) != 2:
        print("usage: python scripts/eval_cases.py data/eval.json", file=sys.stderr)
        sys.exit(2)
    path = sys.argv[1]
    document, formal = load_cases(path, "formal")
    _, extended = load_cases(path, "extended")
    _, historical = load_cases(path, "historical")
    _, combined = load_cases(path, "combined")
    print(f"{os.path.basename(path)}: {len(document['cases'])} cases; "
          f"formal {len(formal)}, extended {len(extended)}, "
          f"historical {len(historical)}, combined {len(combined)}")


if __name__ == "__main__":
    main()
